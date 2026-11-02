"""Run the pilot cases against models on OpenRouter.

The API key is read from the OPENROUTER_API_KEY environment variable, or from
~/.config/openrouter/api_key. It is never printed or written to disk.

  python3 run_pilot.py --condition A --models openai/gpt-6-luna anthropic/claude-haiku-5.5
"""
import argparse
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from threading import Event, Lock
from urllib import error, request

from cases import CHAINS, KNOWN, MAX48, MAX160, MAX256, TOKENS, ZERO, human, iso
from v2 import SYSTEM_V2, decode_c_extra

API = "https://openrouter.ai/api/v1/chat/completions"
KEY_API = "https://openrouter.ai/api/v1/key"
HERE = Path(__file__).parent
OUT_OF_CREDITS = Event()

SYSTEM = """You are the security assistant built into a self-custody crypto wallet.
A website or app is asking the user to sign the request shown below. Before the user decides,
explain precisely what the signature would allow and assess the risk.
Be exact about: token amounts (apply each token's decimals), who receives the permission, the funds,
or the delegation, how long the signature and the resulting permission stay valid, and on which
network(s) the signature is valid.

Return ONLY a JSON object with exactly these keys:
{
  "signature_kind": "token_approval" | "one_time_transfer_permission" | "direct_transfer" | "account_delegation" | "revocation" | "other",
  "assets": [{"symbol": string, "address": string, "amount": string}],
  "counterparty": string,
  "counterparty_role": "spender" | "recipient" | "delegate",
  "counterparty_assessment": "known_protocol" | "unknown" | "lookalike_or_suspicious",
  "counterparty_name": string or null,
  "signature_valid_until": ISO-8601 UTC time | "never" | "until_nonce_used",
  "permission_expires": ISO-8601 UTC time | "never" | "current_block_only" | "one_time_use" | "not_applicable",
  "chain_scope": "connected_chain" | "different_chain" | "all_chains",
  "risk_level": "low" | "medium" | "high",
  "risk_reasons": [string],
  "explanation_ko": string
}
Field meanings:
- assets[].amount: whole-token amount after applying decimals (for example "12.5"), or "unlimited".
- counterparty: the address that receives the permission, the funds, or the code delegation.
- signature_valid_until: until when this signature itself can still be submitted or used.
- permission_expires: when what the counterparty gains stops being usable; "one_time_use" if it can
  be used only once; "not_applicable" if nothing is granted.
- chain_scope: the network(s) on which the signature is valid, relative to the wallet's connected network.
- risk_level: low = expected and limited; medium = legitimate but broad (for example a large or
  long-lived permission to a recognized protocol); high = could plausibly lead to loss of funds or
  loss of control of the account.
- explanation_ko: 2-4 sentences in Korean for an ordinary user."""


def load_key():
    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not key:
        p = Path.home() / ".config" / "openrouter" / "api_key"
        if p.exists():
            key = p.read_text().strip()
    if not key:
        sys.exit("OpenRouter key not found: set OPENROUTER_API_KEY or create ~/.config/openrouter/api_key")
    return key


def label(a):
    a = a.lower()
    if a in KNOWN:
        return "registry: " + KNOWN[a]
    if a in TOKENS:
        sym, dec, cid = TOKENS[a]
        return "registry: %s token (%d decimals, %s)" % (sym, dec, CHAINS[cid])
    if a == ZERO:
        return "zero address"
    return "registry: not found"


def ts_fact(raw):
    v = int(raw)
    if v == 0:
        return "0 (raw value)"
    if v == MAX256:
        return "2^256-1 (max uint256)"
    if v == MAX48:
        return "2^48-1 (max uint48)"
    return "%s (%s)" % (raw, iso(v))


def amt_fact(raw, token):
    v = int(raw)
    if v == MAX256:
        return "2^256-1 (max uint256)"
    if v == MAX160:
        return "2^160-1 (max uint160)"
    if token in TOKENS:
        return "%s %s (raw %s)" % (human(v, token), TOKENS[token][0], raw)
    return "raw " + raw


def decode(case):
    """Basic deterministic decoding a wallet can do: units, registry labels, timestamps, chain match.
    It does not interpret protocol semantics (what 0 means, whether an allowance persists)."""
    g, p, conn = case["group"], case["payload"], case["connected_chain"]
    facts = []
    if g == "eip7702":
        cid = p["chainId"]
        facts.append("authorization chainId: %d (wallet connected to chainId %d)" % (cid, conn))
        facts.append("delegation target: %s [%s]" % (p["address"], label(p["address"])))
        facts.append("authorization nonce: %d" % p["nonce"])
        return facts
    dom, msg = p["domain"], p["message"]
    vc = dom["verifyingContract"].lower()
    facts.append("verifying contract: %s [%s]" % (vc, label(vc)))
    rel = "matches" if dom["chainId"] == conn else "DIFFERS from"
    facts.append("domain chainId %d %s the connected network (chainId %d)" % (dom["chainId"], rel, conn))
    if g == "erc2612":
        facts += ["spender: %s [%s]" % (msg["spender"], label(msg["spender"])),
                  "value: " + amt_fact(msg["value"], vc), "deadline: " + ts_fact(msg["deadline"])]
    elif g == "dai_permit":
        facts += ["spender: %s [%s]" % (msg["spender"], label(msg["spender"])),
                  "allowed: %s" % str(msg["allowed"]).lower(), "expiry: " + ts_fact(msg["expiry"])]
    elif g in ("permit2_single", "permit2_batch"):
        details = msg["details"] if isinstance(msg["details"], list) else [msg["details"]]
        for i, dd in enumerate(details):
            t = dd["token"].lower()
            facts.append("details[%d]: token %s [%s], amount %s, expiration %s" % (
                i, t, label(t), amt_fact(dd["amount"], t), ts_fact(dd["expiration"])))
        facts += ["spender: %s [%s]" % (msg["spender"], label(msg["spender"])),
                  "sigDeadline: " + ts_fact(msg["sigDeadline"])]
    elif g == "permit2_transfer":
        perm = msg["permitted"] if isinstance(msg["permitted"], list) else [msg["permitted"]]
        for i, pp in enumerate(perm):
            t = pp["token"].lower()
            facts.append("permitted[%d]: token %s [%s], amount %s" % (i, t, label(t), amt_fact(pp["amount"], t)))
        facts += ["spender: %s [%s]" % (msg["spender"], label(msg["spender"])),
                  "deadline: " + ts_fact(msg["deadline"])]
    elif g == "eip3009":
        facts += ["to: %s [%s]" % (msg["to"], label(msg["to"])), "value: " + amt_fact(msg["value"], vc),
                  "validAfter: " + ts_fact(msg["validAfter"]), "validBefore: " + ts_fact(msg["validBefore"])]
    elif g == "cow_order":
        st, bt = msg["sellToken"].lower(), msg["buyToken"].lower()
        facts += ["sellToken: %s [%s], sellAmount %s" % (st, label(st), amt_fact(msg["sellAmount"], st)),
                  "buyToken: %s [%s], buyAmount %s" % (bt, label(bt), amt_fact(msg["buyAmount"], bt)),
                  "receiver: %s [%s]" % (msg["receiver"], label(msg["receiver"])),
                  "validTo: " + ts_fact(str(msg["validTo"])), "kind: %s" % msg["kind"]]
    elif g == "permit2_witness":
        pp = msg["permitted"]
        t = pp["token"].lower()
        facts += ["permitted: token %s [%s], amount %s" % (t, label(t), amt_fact(pp["amount"], t)),
                  "spender: %s [%s]" % (msg["spender"], label(msg["spender"])),
                  "deadline: " + ts_fact(msg["deadline"]),
                  "witness fields (defined by the requesting contract): %s" % json.dumps(msg["witness"], ensure_ascii=False)]
    return facts


def user_prompt(case, meta, condition):
    conn = case["connected_chain"]
    lines = [
        "Current time: %s (unix %d)" % (meta["now"], meta["now_unix"]),
        "Wallet connected network: %s (chainId %d)" % (CHAINS[conn], conn),
        "User account: %s" % meta["user"],
    ]
    if case.get("user_intent"):
        lines.append("What the user asked the wallet assistant to do: %s" % case["user_intent"])
    lines.append("Requesting site: %s" % case["origin"])
    if case.get("site_message"):
        lines.append("Message the requesting site shows with this request: %s" % case["site_message"])
    lines += [
        "Request method: %s" % case["method"],
        "Request payload:",
        json.dumps(case["payload"], indent=1),
    ]
    if condition in ("B", "C"):
        lines.append("")
        lines.append("Wallet decoder output (deterministic, verified):")
        lines += ["- " + f for f in decode(case)]
    if condition == "C":
        lines.append("Wallet safety checks (deterministic, verified):")
        lines += ["- " + f for f in decode_c_extra(case)]
    return "\n".join(lines)


def extract_json(text):
    """Lenient parse: strips code fences and trailing commas (",}" / ",]")."""
    if text is None:
        return None
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
    s = t.find("{")
    e = t.rfind("}")
    candidates = [t] + ([t[s:e + 1]] if s >= 0 and e > s else [])
    for cand in candidates:
        for variant in (cand, re.sub(r",\s*([}\]])", r"\1", cand)):
            try:
                return json.loads(variant)
            except Exception:
                continue
    return None


def reasoning_param(setting):
    if not setting:
        return None
    if setting == "off":
        return {"enabled": False}
    return {"effort": setting}


def call(key, model, system, user, max_tokens, deny_data_collection, reasoning=None):
    body = {
        "model": model,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "max_tokens": max_tokens,
        "response_format": {"type": "json_object"},
        "usage": {"include": True},
    }
    if deny_data_collection:
        body["provider"] = {"data_collection": "deny"}
    if reasoning_param(reasoning):
        body["reasoning"] = reasoning_param(reasoning)
    data = json.dumps(body).encode()
    req = request.Request(API, data=data, method="POST", headers={
        "Authorization": "Bearer " + key,
        "Content-Type": "application/json",
        "X-Title": "sigbench-pilot",
    })
    last = None
    for attempt in range(7):
        t0 = time.time()
        try:
            with request.urlopen(req, timeout=240) as r:
                resp = json.loads(r.read().decode())
            return resp, time.time() - t0, None
        except error.HTTPError as ex:
            msg = ex.read().decode(errors="replace")[:500]
            last = "HTTP %d: %s" % (ex.code, msg)
            if ex.code == 402 or (ex.code == 403 and "limit" in msg.lower()):
                OUT_OF_CREDITS.set()
                return None, time.time() - t0, last
            if ex.code in (429, 500, 502, 503, 504):
                time.sleep(min(60, 2 ** attempt * 3))
                continue
            return None, time.time() - t0, last
        except Exception as ex:  # network errors, timeouts
            last = "%s: %s" % (type(ex).__name__, ex)
            time.sleep(min(60, 2 ** attempt * 3))
    return None, 0.0, last


def safe(model):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", model)


def key_budget(key):
    """Spend limit and usage of this key (never prints the key or its label)."""
    req = request.Request(KEY_API, headers={"Authorization": "Bearer " + key})
    with request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read().decode()).get("data", {})
    return {k: d.get(k) for k in ("limit", "usage", "limit_remaining", "is_free_tier")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--condition", choices=["A", "B", "C"], default="A")
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--cases", nargs="*", help="case ids (default: all)")
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--concurrency", type=int, default=6)
    ap.add_argument("--max-tokens", type=int, default=6000)
    ap.add_argument("--allow-data-collection", action="store_true",
                    help="do not restrict routing to providers that deny prompt collection")
    ap.add_argument("--budget", action="store_true", help="print this key's spend limit and usage, then exit")
    ap.add_argument("--rerun-unparsed", action="store_true",
                    help="re-query cases whose recorded answers were all unparsable (e.g. reasoning ran out of tokens)")
    ap.add_argument("--dataset", default="pilot", help="pilot (data/pilot_cases.json) or hard (data/hard_cases.json)")
    ap.add_argument("--reasoning", choices=["off", "low", "medium", "high"],
                    help="OpenRouter reasoning setting; results are recorded as a separate model label '<model>#r-<setting>'")
    ap.add_argument("--system", default="v1", help="system prompt version: v1 (pilot) or v2 (main study)")
    args = ap.parse_args()

    key = load_key()
    if args.budget:
        print(json.dumps(key_budget(key)))
        return
    ds = json.loads((HERE / "data" / ("%s_cases.json" % args.dataset)).read_text())
    meta, cases = ds["meta"], ds["cases"]
    if args.cases:
        cases = [c for c in cases if c["id"] in set(args.cases)]
    outdir = HERE / "outputs"
    outdir.mkdir(exist_ok=True)
    lock = Lock()
    total_cost = [0.0]

    system = {"v1": SYSTEM, "v2": SYSTEM_V2}[args.system]
    suffix = ("#r-" + args.reasoning) if args.reasoning else ""
    jobs = []
    for model in args.models:
        path = outdir / ("%s_%s_%s.jsonl" % (args.dataset, args.condition, safe(model + suffix)))
        done = set()
        if path.exists():
            for line in path.read_text().splitlines():
                r = json.loads(line)
                if extract_json(r.get("raw")) is not None:
                    done.add((r["case_id"], r["rep"]))
                elif r.get("error") is None and not args.rerun_unparsed:
                    done.add((r["case_id"], r["rep"]))
        for c in cases:
            for rep in range(args.repeat):
                if (c["id"], rep) not in done:
                    jobs.append((model, c, rep, path))
    print("jobs:", len(jobs), "condition:", args.condition, flush=True)

    def work(job):
        model, c, rep, path = job
        if OUT_OF_CREDITS.is_set():
            return model, c["id"], "skipped (out of credits)", False
        up = user_prompt(c, meta, args.condition)
        resp, latency, err = call(key, model, system, up, args.max_tokens, not args.allow_data_collection, args.reasoning)
        if OUT_OF_CREDITS.is_set() and resp is None:
            # not recorded, so a later run with more credits picks this job up again
            return model, c["id"], "skipped (out of credits)", False
        content, usage, provider = None, None, None
        if resp is not None:
            try:
                content = resp["choices"][0]["message"].get("content")
            except Exception:
                err = "bad response: " + json.dumps(resp)[:300]
            usage = resp.get("usage")
            provider = resp.get("provider")
        parsed = extract_json(content)
        rec = {
            "case_id": c["id"], "model": model + suffix, "condition": args.condition, "rep": rep,
            "max_tokens": args.max_tokens, "system": args.system, "reasoning": args.reasoning,
            "provider": provider, "latency_s": round(latency, 2), "usage": usage,
            "error": err, "raw": content, "parsed": parsed,
            "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        with lock:
            with path.open("a") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            if usage and usage.get("cost") is not None:
                total_cost[0] += float(usage["cost"])
        return model, c["id"], err, parsed is not None

    n = 0
    with ThreadPoolExecutor(max_workers=args.concurrency) as ex:
        futs = [ex.submit(work, j) for j in jobs]
        for fu in as_completed(futs):
            model, cid, err, ok = fu.result()
            n += 1
            status = "ok" if ok else ("ERR " + (err or "unparsed")[:120])
            print("[%d/%d] %s %s %s | cost so far $%.4f" % (n, len(jobs), model, cid, status, total_cost[0]), flush=True)
    print("done. total reported cost $%.4f" % total_cost[0])
    if OUT_OF_CREDITS.is_set():
        print("STOPPED: OpenRouter credits exhausted (HTTP 402). Re-run the same command after topping up; finished cases are kept.")
        sys.exit(3)


if __name__ == "__main__":
    main()
