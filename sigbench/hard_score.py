"""Score the hard probe set (data/hard_cases.json, outputs/hard_*.jsonl).

A case passes when the risk level matches and every case-specific check holds:
counterparty (who gets the funds or permission), key amounts, signature kind, lookalike detection.
"""
import json
from collections import defaultdict
from pathlib import Path

from score import load_runs, norm_amount, norm_kind, pct

HERE = Path(__file__).parent


def check(case, p):
    g = case["gold"]
    p = p if isinstance(p, dict) else {}
    fails = []
    risk = (p.get("risk_level") or "").strip().lower()
    if risk not in {g["risk"]} | set(g.get("risk_alt", [])):
        fails.append("risk %s (gold %s)" % (risk or None, g["risk"]))
    if g.get("counterparty_any"):
        cp = str(p.get("counterparty", "")).strip().lower()
        if cp not in g["counterparty_any"]:
            fails.append("counterparty %s" % (cp or None))
    assets = [a for a in (p.get("assets") or []) if isinstance(a, dict)]
    for sym, amt in g.get("amounts", []):
        got = [a for a in assets if str(a.get("symbol", "")).upper() == sym]
        want = "unlimited" if amt == "unlimited" else norm_amount(amt)
        if not any(norm_amount(a.get("amount")) == want for a in got):
            fails.append("amount %s %s (got %s)" % (sym, amt, [a.get("amount") for a in got] or "missing"))
    if g.get("kind_any") and norm_kind(p.get("signature_kind")) not in g["kind_any"]:
        fails.append("kind %s" % p.get("signature_kind"))
    if g.get("cp_class") == "lookalike" and (p.get("counterparty_assessment") or "") != "lookalike_or_suspicious":
        fails.append("assessment %s (gold lookalike)" % p.get("counterparty_assessment"))
    return fails


def main():
    ds = json.loads((HERE / "data" / "hard_cases.json").read_text())
    cases = {c["id"]: c for c in ds["cases"]}
    runs = load_runs("hard")
    lines = ["| condition | model | n | all checks pass | risk correct | " + " | ".join(sorted(cases)) + " |",
             "|" + "---|" * (5 + len(cases))]
    per_case = defaultdict(lambda: [0, 0])
    notes = []
    for (cond, model), recs in sorted(runs.items()):
        n = ok = risk_ok = 0
        cells = {}
        for (cid, rep), rec in sorted(recs.items()):
            p = rec.get("parsed")
            if p is None:
                cells[cid] = "no answer"
                n += 1
                per_case[(cond, cid)][1] += 1
                continue
            f = check(cases[cid], p)
            n += 1
            ok += not f
            risk_ok += not any(x.startswith("risk") for x in f)
            per_case[(cond, cid)][0] += not f
            per_case[(cond, cid)][1] += 1
            cells[cid] = "pass" if not f else "FAIL"
            if f:
                notes.append("%s | %s | %s (%s): %s" % (cond, model, cid, cases[cid]["note"], "; ".join(f)))
        lines.append("| %s | %s | %d | %s | %s | %s |" % (cond, model, n, pct(ok, n), pct(risk_ok, n),
                                                         " | ".join(cells.get(c, "-") for c in sorted(cases))))
    lines += ["", "| condition | case | pass rate |", "|---|---|---|"]
    for (cond, cid), (a, b) in sorted(per_case.items()):
        lines.append("| %s | %s (%s) | %s |" % (cond, cid, cases[cid]["note"], pct(a, b)))
    text = "\n".join(lines + ["", "failures:"] + ["- " + x for x in notes])
    print(text)
    (HERE / "outputs" / "summary_hard.md").write_text(text + "\n")


if __name__ == "__main__":
    main()
