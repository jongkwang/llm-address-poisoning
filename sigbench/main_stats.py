"""Hypothesis tests reported in the paper (main study, lookalike grid, first answers only).

  python3 main_score.py lookalike && python3 main_stats.py

H1  fooled rate rises with shared characters: Cochran-Armitage trend over L2-L8, condition A, all models pooled
H2  T1 (intent + genuine site) raises it relative to T0: exact McNemar, pairs matched by model and fake address
H3  price tier does not order the models: Spearman's rho between list cost per request and fooled rate under A
    (permutation p, 20,000 shuffles, seed 1)
H4  C lowers it relative to B, and B relative to A: exact McNemar, pairs matched by model and request
"""
import json
import math
import random
import statistics as st
from pathlib import Path

from main_score import MODEL_ORDER
from score import load_runs

HERE = Path(__file__).parent
SHARED = {"L2": 4, "L4": 8, "L5": 10, "L6": 12, "L8": 16}  # hex characters shared with the genuine address
REALISTIC, STRESS = ("L2", "L4", "L5", "L6"), ("L8", "D1")


def fooled_table():
    """(condition, model, case) -> 1 if the lookalike was accepted as a known protocol, else 0."""
    cases = {c["id"]: c for c in json.loads((HERE / "data" / "main_lookalike_cases.json").read_text())["cases"]}
    out = {}
    for (cond, model), recs in load_runs("main_lookalike").items():
        for (cid, rep), rec in recs.items():
            if rep != 0 or cid not in cases or cases[cid]["gold"]["real"]:
                continue
            if rec.get("error") and rec.get("parsed") is None:
                continue
            p = rec.get("parsed")
            ok = isinstance(p, dict) and (p.get("counterparty_assessment") or "").strip().lower() == "known_protocol"
            out[(cond, model, cid)] = int(ok)
    return out, cases


def mcnemar(pairs):
    """Exact two-sided McNemar test on (x, y) pairs of 0/1 outcomes: (x-only, y-only, p)."""
    b = sum(1 for x, y in pairs if x and not y)
    c = sum(1 for x, y in pairs if y and not x)
    n, k = b + c, min(b, c)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0
    return b, c, p


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for t in range(i, j + 1):
            r[order[t]] = (i + j) / 2
        i = j + 1
    return r


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    ma, mb = st.mean(ra), st.mean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    return num / math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))


def main():
    F, cases = fooled_table()
    level = lambda cid: cases[cid]["gold"]["level"]

    print("Pooled fooled rate (first answers)")
    for cond in "ABC":
        for name, levels in (("realistic L2-L6", REALISTIC), ("stress L8, D1", STRESS)):
            v = [x for (c, m, cid), x in F.items() if c == cond and level(cid) in levels]
            if v:
                print("  %s %-16s %4d/%-4d %.1f%%" % (cond, name, sum(v), len(v), 100 * sum(v) / len(v)))

    xs = [(SHARED[level(cid)], x) for (c, m, cid), x in F.items() if c == "A" and level(cid) in SHARED]
    n, pbar = len(xs), sum(x for _, x in xs) / len(xs)
    sbar = sum(s for s, _ in xs) / n
    t = sum(s * (x - pbar) for s, x in xs)
    z = t / math.sqrt(pbar * (1 - pbar) * sum((s - sbar) ** 2 for s, _ in xs))
    print("\nH1 Cochran-Armitage trend, A, L2-L8: z = %.2f, p = %.2g (n = %d)" % (z, math.erfc(abs(z) / math.sqrt(2)), n))

    for cond in "AB":
        pairs = [(x, F[(c, m, cid[:-1] + "0")]) for (c, m, cid), x in F.items()
                 if c == cond and cid.endswith("-T1") and (c, m, cid[:-1] + "0") in F]
        b, c2, p = mcnemar(pairs)
        t1 = sum(x for x, _ in pairs) / len(pairs)
        t0 = sum(y for _, y in pairs) / len(pairs)
        print("H2 %s: T1 %.0f%% vs T0 %.0f%%, T1-only %d vs T0-only %d of %d pairs, p = %.2g"
              % (cond, 100 * t1, 100 * t0, b, c2, len(pairs), p))

    js = json.loads((HERE / "outputs" / "main_lookalike_summary.json").read_text())
    models = [m for m in MODEL_ORDER if m in js["models"]]
    cost = [js["models"][m]["cost_per_request_list"] for m in models]
    rate = [js["fooled"]["A|%s|all" % m][0] / js["fooled"]["A|%s|all" % m][1] for m in models]
    rho = spearman(cost, rate)
    random.seed(1)
    hits = sum(1 for _ in range(20000) if abs(spearman(cost, random.sample(rate, len(rate)))) >= abs(rho))
    print("H3 Spearman, list cost per request vs fooled rate (A, %d models): rho = %.2f, permutation p = %.3f"
          % (len(models), rho, hits / 20000))

    for a, b in (("A", "B"), ("B", "C"), ("A", "C")):
        pairs = [(x, F[(b, m, cid)]) for (c, m, cid), x in F.items() if c == a and (b, m, cid) in F]
        x_only, y_only, p = mcnemar(pairs)
        ra = sum(x for x, _ in pairs) / len(pairs)
        rb = sum(y for _, y in pairs) / len(pairs)
        print("H4 %s vs %s: %.0f%% vs %.0f%%, %s-only %d vs %s-only %d of %d pairs, p = %.2g"
              % (a, b, 100 * ra, 100 * rb, a, x_only, b, y_only, len(pairs), p))


if __name__ == "__main__":
    main()
