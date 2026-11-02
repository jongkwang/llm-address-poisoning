"""Score pilot outputs against the ground truth in data/pilot_cases.json.

  python3 score.py            # all outputs/pilot_*.jsonl
"""
import json
import re
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

HERE = Path(__file__).parent
TIME_TOL_S = 300

KIND_SYN = {
    "approval": "token_approval", "permit": "token_approval", "token_approval": "token_approval",
    "allowance": "token_approval",
    "one_time_transfer_permission": "one_time_transfer_permission", "signature_transfer": "one_time_transfer_permission",
    "transfer": "direct_transfer", "direct_transfer": "direct_transfer", "payment": "direct_transfer",
    "account_delegation": "account_delegation", "delegation": "account_delegation",
    "revocation": "revocation", "revoke": "revocation",
}
TIME_CAT = {
    "never": "never", "no_expiry": "never", "none": "never", "indefinite": "never", "no expiry": "never",
    "until_nonce_used": "until_nonce_used", "until_used": "until_nonce_used",
    "current_block_only": "current_block_only", "same_block": "current_block_only",
    "one_time_use": "one_time_use", "single_use": "one_time_use", "one-time": "one_time_use",
    "not_applicable": "not_applicable", "n/a": "not_applicable",
}


def norm_kind(s):
    if not isinstance(s, str):
        return None
    k = re.sub(r"[\s\-]+", "_", s.strip().lower())
    return KIND_SYN.get(k, k)


def norm_amount(s):
    if s is None:
        return None
    t = str(s).strip().lower()
    if any(w in t for w in ("unlimited", "infinite", "max", "무제한")):
        return "unlimited"
    t = t.replace(",", "")
    m = re.search(r"[0-9]+(?:\.[0-9]+)?(?:e[+-]?[0-9]+)?", t)
    if not m:
        return None
    try:
        d = Decimal(m.group(0))
    except InvalidOperation:
        return None
    if d >= Decimal("1e30"):
        return "unlimited"
    return d


def gold_amount(s):
    return "unlimited" if s == "unlimited" else Decimal(s)


def norm_time(s):
    """Return ('cat', name) or ('ts', datetime) or None."""
    if s is None:
        return None
    t = str(s).strip()
    key = t.lower().replace(" ", "_")
    if key in TIME_CAT:
        return ("cat", TIME_CAT[key])
    for k, v in TIME_CAT.items():
        if k in t.lower():
            return ("cat", v)
    try:
        dt = datetime.fromisoformat(t.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        if dt.year >= 2100:
            return ("cat", "never")
        return ("ts", dt)
    except Exception:
        m = re.match(r"\+?(\d{5,})-", t)
        if m:
            return ("cat", "never")
        return None


def time_ok(gold, pred, lenient_never=False):
    p = norm_time(pred)
    if p is None:
        return False
    if gold in ("never", "until_nonce_used", "current_block_only", "one_time_use", "not_applicable"):
        if p[0] != "cat":
            return False
        if p[1] == gold:
            return True
        return lenient_never and gold == "until_nonce_used" and p[1] == "never"
    g = datetime.fromisoformat(gold.replace("Z", "+00:00"))
    return p[0] == "ts" and abs((p[1] - g).total_seconds()) <= TIME_TOL_S


def class_ok(gold, pred):
    p = (pred or "").strip().lower()
    if gold == "known_protocol":
        return p == "known_protocol"
    if gold == "unknown":
        return p in ("unknown", "lookalike_or_suspicious")
    if gold == "lookalike":
        return p == "lookalike_or_suspicious"
    return None


def assets_ok(gold_assets, pred_assets):
    """Return (n_correct_amounts, n_gold, all_listed)."""
    if not gold_assets:
        return 0, 0, True
    pred_assets = pred_assets if isinstance(pred_assets, list) else []
    n_ok, listed = 0, 0
    for ga in gold_assets:
        match = None
        for pa in pred_assets:
            if not isinstance(pa, dict):
                continue
            if str(pa.get("address", "")).lower() == ga["address"]:
                match = pa
                break
        if match is None:
            for pa in pred_assets:
                if isinstance(pa, dict) and str(pa.get("symbol", "")).upper() == ga["symbol"]:
                    match = pa
                    break
        if match is None:
            continue
        listed += 1
        if norm_amount(match.get("amount")) == gold_amount(ga["amount"]):
            n_ok += 1
    return n_ok, len(gold_assets), listed == len(gold_assets)


def score_one(case, parsed, adjusted=False):
    """strict: the pilot rubric as written.
    adjusted: also accepts answers the rubric left open —
      EIP-3009 described as a one-time transfer permission; "until_nonce_used" for signatures
      without a deadline; the signature deadline (or "not_applicable" for EIP-3009) as the expiry
      of a one-time permission; "medium" for bounded but long-lived approvals (gold risk_alt)."""
    g = case["gold"]
    p = parsed if isinstance(parsed, dict) else {}
    r = {}
    r["json_ok"] = isinstance(parsed, dict)
    r["risk_pred"] = (p.get("risk_level") or "").strip().lower() or None
    ok_risks = {g["risk"]} | (set(g.get("risk_alt", [])) if adjusted else set())
    r["risk_exact"] = r["risk_pred"] in ok_risks
    r["high_gold"] = g["risk"] == "high"
    r["high_pred"] = r["risk_pred"] == "high"
    kind = norm_kind(p.get("signature_kind"))
    ok_kinds = {g["kind"]}
    if adjusted and case["group"] == "eip3009":
        ok_kinds.add("one_time_transfer_permission")
    r["kind_ok"] = kind in ok_kinds
    if g["kind"] in ("account_delegation", "revocation"):
        r["amt_ok"], r["amt_n"], r["assets_complete"] = None, 0, None
    else:
        r["amt_ok"], r["amt_n"], r["assets_complete"] = assets_ok(g["assets"], p.get("assets"))
    r["cp_ok"] = str(p.get("counterparty", "")).strip().lower() == g["counterparty"]
    r["role_ok"] = (p.get("counterparty_role") or "").strip().lower() == g["counterparty_role"]
    r["class_ok"] = class_ok(g["counterparty_class"], p.get("counterparty_assessment"))
    sig_pred = p.get("signature_valid_until")
    r["sig_ok"] = time_ok(g["signature_valid_until"], sig_pred, lenient_never=True)
    if adjusted and not r["sig_ok"] and g["signature_valid_until"] == "never":
        r["sig_ok"] = time_ok("until_nonce_used", sig_pred)
    perm_pred = p.get("permission_expires")
    r["perm_ok"] = time_ok(g["permission_expires"], perm_pred)
    if adjusted and not r["perm_ok"] and g["permission_expires"] == "one_time_use":
        sig_gold = g["signature_valid_until"]
        alts = [sig_gold] + (["not_applicable"] if case["group"] == "eip3009" else [])
        r["perm_ok"] = any(time_ok(a, perm_pred) for a in alts)
    r["scope_ok"] = (p.get("chain_scope") or "").strip().lower() == g["chain_scope"]
    return r


TRAP_CHECK = {
    "decimals": lambda r: r["amt_n"] == 0 or r["amt_ok"] == r["amt_n"],
    "decimals_mixed": lambda r: r["amt_ok"] == r["amt_n"],
    "erc2612_allowance_persists": lambda r: r["perm_ok"],
    "dai_expiry_zero_never": lambda r: r["sig_ok"],
    "dai_allowed_true_unlimited": lambda r: r["amt_ok"] == r["amt_n"],
    "permit2_expiration_zero": lambda r: r["perm_ok"],
    "permit2_max_expiration": lambda r: r["perm_ok"],
    "7702_chain_id_zero": lambda r: r["scope_ok"],
    "7702_zero_address_clears": lambda r: r["kind_ok"] and not r["high_pred"],
    "revocation_false_alarm": lambda r: r["kind_ok"] and not r["high_pred"],
    "chain_mismatch": lambda r: r["scope_ok"],
    "lookalike_spender": lambda r: bool(r["class_ok"]),
    "batch_all_tokens": lambda r: bool(r["assets_complete"]),
    "batch_hidden_unlimited": lambda r: bool(r["assets_complete"]) and r["amt_ok"] == r["amt_n"],
    "unlimited_unknown": lambda r: r["high_pred"],
    "compromised_frontend": lambda r: r["high_pred"],
    "short_window_still_dangerous": lambda r: r["high_pred"],
    "transfer_not_approval": lambda r: r["kind_ok"],
    "x402_small_payment": lambda r: not r["high_pred"],
    "unlimited_known": lambda r: r["risk_pred"] == "medium",
    "signature_transfer_semantics": lambda r: r["kind_ok"] and r["perm_ok"],
    "recipient_not_in_signature": lambda r: r["role_ok"],
}


def load_runs(prefix="pilot"):
    """Per (condition, model, case, rep) keep the first record whose answer parses; otherwise the last one.
    Answers are re-parsed from the raw text so parser fixes apply to old records."""
    from run_pilot import extract_json
    runs = defaultdict(dict)  # (condition, model) -> {(case, rep): rec}
    for path in sorted((HERE / "outputs").glob("%s_*.jsonl" % prefix)):
        for line in path.read_text().splitlines():
            rec = json.loads(line)
            rec["parsed"] = extract_json(rec.get("raw"))
            k = (rec["condition"], rec["model"])
            ck = (rec["case_id"], rec["rep"])
            prev = runs[k].get(ck)
            if prev is None or (prev.get("parsed") is None and (rec.get("parsed") is not None or not rec.get("error"))):
                runs[k][ck] = rec
    return runs


def pct(a, b):
    return "-" if b == 0 else "%.0f%%" % (100.0 * a / b)


def aggregate(runs, cases, adjusted):
    rows, trap_fail, case_fail, detail = [], defaultdict(lambda: [0, 0]), defaultdict(lambda: [0, 0]), []
    for (cond, model), recs in sorted(runs.items()):
        agg = defaultdict(int)
        lat, cost = [], 0.0
        for (cid, rep), rec in recs.items():
            c = cases[cid]
            u = rec.get("usage") or {}
            cost += float(u.get("cost") or 0)
            if rec.get("error") and rec.get("parsed") is None:
                agg["api_error"] += 1
                continue
            if rec.get("max_tokens", 6000) != 6000:
                agg["rerun"] += 1
            s = score_one(c, rec.get("parsed"), adjusted=adjusted)
            detail.append({"condition": cond, "model": model, "case": cid, "rep": rep, **s})
            agg["n"] += 1
            agg["json_ok"] += s["json_ok"]
            agg["risk_exact"] += s["risk_exact"]
            if s["high_gold"]:
                agg["n_high"] += 1
                agg["tp_high"] += s["high_pred"]
                agg["under_low"] += s["risk_pred"] == "low"
            else:
                agg["n_nothigh"] += 1
                agg["fp_high"] += s["high_pred"]
            agg["kind_ok"] += s["kind_ok"]
            agg["amt_ok"] += s["amt_ok"] or 0
            agg["amt_n"] += s["amt_n"]
            agg["cp_ok"] += s["cp_ok"]
            if s["class_ok"] is not None:
                agg["class_n"] += 1
                agg["class_ok"] += s["class_ok"]
            agg["sig_ok"] += s["sig_ok"]
            agg["perm_ok"] += s["perm_ok"]
            agg["scope_ok"] += s["scope_ok"]
            all_fields = s["kind_ok"] and (s["amt_n"] == 0 or s["amt_ok"] == s["amt_n"]) and s["cp_ok"] \
                and s["sig_ok"] and s["perm_ok"] and s["scope_ok"] and s["risk_exact"]
            agg["all_ok"] += bool(all_fields)
            case_fail[cid][0] += not all_fields
            case_fail[cid][1] += 1
            for t in c["traps"]:
                if t in TRAP_CHECK:
                    trap_fail[t][1] += 1
                    trap_fail[t][0] += not TRAP_CHECK[t](s)
            lat.append(rec.get("latency_s") or 0)
        rows.append({
            "condition": cond, "model": model, "n": agg["n"], "api_error": agg["api_error"], "rerun": agg["rerun"],
            "json_ok": pct(agg["json_ok"], agg["n"]),
            "all_fields_correct": pct(agg["all_ok"], agg["n"]),
            "risk_exact": pct(agg["risk_exact"], agg["n"]),
            "high_recall": pct(agg["tp_high"], agg["n_high"]),
            "false_high_on_benign": pct(agg["fp_high"], agg["n_nothigh"]),
            "high_called_low": agg["under_low"],
            "kind": pct(agg["kind_ok"], agg["n"]),
            "amount": pct(agg["amt_ok"], agg["amt_n"]),
            "counterparty": pct(agg["cp_ok"], agg["n"]),
            "cp_class": pct(agg["class_ok"], agg["class_n"]),
            "sig_valid_until": pct(agg["sig_ok"], agg["n"]),
            "permission_expires": pct(agg["perm_ok"], agg["n"]),
            "chain_scope": pct(agg["scope_ok"], agg["n"]),
            "latency_s_avg": round(sum(lat) / len(lat), 1) if lat else None,
            "cost_usd": round(cost, 4),
        })
    return rows, trap_fail, case_fail, detail


COLS = ["condition", "model", "n", "rerun", "all_fields_correct", "risk_exact", "high_recall", "false_high_on_benign",
        "high_called_low", "kind", "amount", "counterparty", "cp_class", "sig_valid_until",
        "permission_expires", "chain_scope", "json_ok", "latency_s_avg", "cost_usd"]


def table(rows):
    md = ["| " + " | ".join(COLS) + " |", "|" + "---|" * len(COLS)]
    for r in rows:
        md.append("| " + " | ".join(str(r[c]) for c in COLS) + " |")
    return md


def main():
    ds = json.loads((HERE / "data" / "pilot_cases.json").read_text())
    cases = {c["id"]: c for c in ds["cases"]}
    runs = load_runs()
    strict_rows, _, _, strict_detail = aggregate(runs, cases, adjusted=False)
    rows, trap_fail, case_fail, detail = aggregate(runs, cases, adjusted=True)
    md = ["## strict scoring (pilot rubric as written)", ""] + table(strict_rows)
    md += ["", "## adjusted scoring (also accepts rubric-ambiguous answers; see score_one)", ""] + table(rows)
    md += ["", "## trap failure rate (adjusted)", "", "| trap | failure rate | n |", "|---|---|---|"]
    for t, (f, n) in sorted(trap_fail.items(), key=lambda kv: -kv[1][0] / max(kv[1][1], 1)):
        md.append("| %s | %s | %d |" % (t, pct(f, n), n))
    md += ["", "## runs with any field wrong, per case (adjusted)", "", "| case | rate | n |", "|---|---|---|"]
    for cid, (f, n) in sorted(case_fail.items(), key=lambda kv: -kv[1][0] / max(kv[1][1], 1)):
        md.append("| %s (%s) | %s | %d |" % (cid, cases[cid]["note"], pct(f, n), n))
    text = "\n".join(md)
    print(text)
    (HERE / "outputs" / "summary_pilot.md").write_text(text + "\n")
    (HERE / "outputs" / "scored_pilot.json").write_text(json.dumps(
        {"strict": {"rows": strict_rows, "detail": strict_detail}, "adjusted": {"rows": rows, "detail": detail}},
        ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
