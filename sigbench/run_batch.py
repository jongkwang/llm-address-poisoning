"""Submit and collect OpenRouter Batch API jobs (50% of standard token prices, completes within 24h).

Writes results in the same JSONL format as run_pilot.py (latency_s is null for batch answers).

  python3 run_batch.py submit --dataset main_lookalike --condition B --model anthropic/claude-sonnet-5.5
  python3 run_batch.py poll            # fetch finished batches listed in outputs/batches.json
"""
import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib import error, request

from run_pilot import SYSTEM, extract_json, load_key, safe, user_prompt
from v2 import SYSTEM_V2

HERE = Path(__file__).parent
API = "https://openrouter.ai/api/v1/batches"
REGISTRY = HERE / "outputs" / "batches.json"


def http(method, url, key, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = request.Request(url, data=data, method=method,
                          headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    try:
        with request.urlopen(req, timeout=300) as r:
            return r.status, json.loads(r.read().decode() or "{}")
    except error.HTTPError as ex:
        return ex.code, {"error": ex.read().decode(errors="replace")[:800]}


def registry():
    return json.loads(REGISTRY.read_text()) if REGISTRY.exists() else []


def label(model, effort):
    return model + ("#r-" + effort if effort else "")


def out_path(dataset, cond, model, effort):
    return HERE / "outputs" / ("%s_%s_%s.jsonl" % (dataset, cond, safe(label(model, effort))))


def done_keys(path):
    keys = set()
    if path.exists():
        for line in path.read_text().splitlines():
            r = json.loads(line)
            if extract_json(r.get("raw")) is not None or r.get("error") is None:
                keys.add((r["case_id"], r["rep"]))
    return keys


def submit(args, key):
    ds = json.loads((HERE / "data" / ("%s_cases.json" % args.dataset)).read_text())
    meta, cases = ds["meta"], ds["cases"]
    if args.cases:
        cases = [c for c in cases if c["id"] in set(args.cases)]
    system = {"v1": SYSTEM, "v2": SYSTEM_V2}[args.system]
    path = out_path(args.dataset, args.condition, args.model, args.effort)
    done = done_keys(path)
    pending = set()  # custom_ids already submitted in batches not yet collected
    for b in registry():
        if b["path"] == str(path) and b.get("status") not in ("collected", "failed"):
            pending |= set(b["custom_ids"])
    reqs = []
    for c in cases:
        for rep in range(args.rep_start, args.rep_start + args.repeat):
            cid = "%s__%d" % (c["id"], rep)
            if (c["id"], rep) in done or cid in pending:
                continue
            body = {"messages": [{"role": "system", "content": system},
                                 {"role": "user", "content": user_prompt(c, meta, args.condition)}],
                    "max_tokens": args.max_tokens, "response_format": {"type": "json_object"}}
            if args.effort:
                body["reasoning"] = {"effort": args.effort}
            reqs.append({"custom_id": cid, "body": body})
    if not reqs:
        print("nothing to submit for", path.name)
        return
    payload = {"endpoint": "/v1/chat/completions", "model": args.model, "completion_window": "24h"}
    if not args.allow_data_collection:
        payload["provider"] = {"data_collection": "deny"}
    payload["requests"] = reqs  # must be the last key
    status, resp = http("POST", API, key, payload)
    if status not in (200, 201, 202):
        sys.exit("submit failed (%s): %s" % (status, resp))
    bid = resp.get("id") or (resp.get("data") or {}).get("id")
    reg = registry()
    reg.append({"id": bid, "model": args.model, "effort": args.effort, "dataset": args.dataset,
                "condition": args.condition, "system": args.system, "max_tokens": args.max_tokens,
                "path": str(path), "custom_ids": [r["custom_id"] for r in reqs], "status": "submitted",
                "submitted": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
    REGISTRY.write_text(json.dumps(reg, indent=1))
    print("submitted batch %s: %d requests -> %s" % (bid, len(reqs), path.name))


def poll(args, key):
    reg = registry()
    for b in reg:
        if b.get("status") in ("collected", "failed"):
            continue
        status, resp = http("GET", "%s/%s" % (API, b["id"]), key)
        d = resp.get("data", resp)
        st = d.get("status")
        counts = d.get("request_counts") or d.get("counts")
        print("%s %s %s %s: %s %s" % (b["id"], b["model"], b["dataset"], b["condition"], st, counts or ""))
        results = d.get("results")
        if st == "failed" and not results:
            b["status"] = "failed"  # nothing was run or billed; a later submit picks these requests up again
            print("  failed:", (d.get("error") or {}).get("message", "")[:200])
            continue
        if not results:
            continue
        path = Path(b["path"])
        with path.open("a") as f:
            for r in results:
                case_id, rep = r["custom_id"].rsplit("__", 1)
                resp_body = r.get("response") or {}
                body = resp_body.get("body", resp_body)
                content, usage, err = None, None, None
                if r.get("error"):
                    err = json.dumps(r["error"])[:300]
                else:
                    try:
                        content = body["choices"][0]["message"].get("content")
                    except Exception:
                        err = "bad response: " + json.dumps(body)[:300]
                    usage = body.get("usage") or r.get("usage")
                rec = {"case_id": case_id, "model": label(b["model"], b["effort"]), "condition": b["condition"],
                       "rep": int(rep), "max_tokens": b["max_tokens"], "system": b["system"],
                       "reasoning": b["effort"], "batch": b["id"], "provider": body.get("provider"),
                       "latency_s": None, "usage": usage, "error": err, "raw": content,
                       "parsed": extract_json(content),
                       "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        b["status"] = "collected"
        print("  collected %d results -> %s" % (len(results), path.name))
    REGISTRY.write_text(json.dumps(reg, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["submit", "poll"])
    ap.add_argument("--dataset", default="main_lookalike")
    ap.add_argument("--condition", choices=["A", "B", "C"], default="A")
    ap.add_argument("--model")
    ap.add_argument("--effort", choices=["low", "medium", "high", "xhigh", "max"])
    ap.add_argument("--system", default="v2")
    ap.add_argument("--cases", nargs="*")
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--rep-start", type=int, default=0)
    ap.add_argument("--max-tokens", type=int, default=12000)
    ap.add_argument("--allow-data-collection", action="store_true")
    args = ap.parse_args()
    key = load_key()
    if args.action == "submit":
        if not args.model:
            sys.exit("--model is required")
        submit(args, key)
    else:
        poll(args, key)


if __name__ == "__main__":
    main()
