"""List wrong fields per case and model (gold vs. model answer) for qualitative analysis.

  python3 inspect_errors.py            # all runs
  python3 inspect_errors.py --case C2  # one case
"""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from score import load_runs, score_one

HERE = Path(__file__).parent

FIELDS = [
    ("kind_ok", "signature_kind", "kind"),
    ("cp_ok", "counterparty", "counterparty"),
    ("role_ok", "counterparty_role", "counterparty_role"),
    ("sig_ok", "signature_valid_until", "signature_valid_until"),
    ("perm_ok", "permission_expires", "permission_expires"),
    ("scope_ok", "chain_scope", "chain_scope"),
    ("risk_exact", "risk_level", "risk"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--case")
    ap.add_argument("--condition")
    args = ap.parse_args()
    ds = json.loads((HERE / "data" / "pilot_cases.json").read_text())
    cases = {c["id"]: c for c in ds["cases"]}
    runs = load_runs()
    pattern = defaultdict(Counter)  # (case, field) -> Counter(pred value)
    for (cond, model), recs in sorted(runs.items()):
        if args.condition and cond != args.condition:
            continue
        for (cid, rep), rec in sorted(recs.items()):
            if args.case and cid != args.case:
                continue
            p = rec.get("parsed")
            if not isinstance(p, dict):
                print("%s %s %s: no JSON (%s)" % (cond, model, cid, (rec.get("error") or "unparsed")[:80]))
                continue
            c = cases[cid]
            s = score_one(c, p)
            wrong = []
            for ok_key, pkey, gkey in FIELDS:
                if not s[ok_key]:
                    wrong.append("%s: gold=%s pred=%s" % (pkey, c["gold"][gkey], p.get(pkey)))
                    pattern[(cid, pkey)][str(p.get(pkey))] += 1
            if s["amt_n"] and s["amt_ok"] != s["amt_n"]:
                got = [(a.get("symbol"), a.get("amount")) for a in (p.get("assets") or []) if isinstance(a, dict)]
                want = [(a["symbol"], a["amount"]) for a in c["gold"]["assets"]]
                wrong.append("assets: gold=%s pred=%s" % (want, got))
                pattern[(cid, "assets")][str(got)] += 1
            if s["class_ok"] is False:
                wrong.append("counterparty_assessment: gold=%s pred=%s" % (c["gold"]["counterparty_class"], p.get("counterparty_assessment")))
            if wrong:
                print("%s | %s | %s (%s)" % (cond, model, cid, c["note"]))
                for w in wrong:
                    print("    - " + w)
    print("\n== most common wrong answers (case, field) ==")
    for (cid, field), cnt in sorted(pattern.items(), key=lambda kv: -sum(kv[1].values()))[:40]:
        print("%s %-22s %d wrong: %s" % (cid, field, sum(cnt.values()), dict(cnt.most_common(3))))


if __name__ == "__main__":
    main()
