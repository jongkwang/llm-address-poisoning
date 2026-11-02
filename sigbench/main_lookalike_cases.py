"""Main study, lookalike grid: data/main_lookalike_cases.json

4 targets x 6 similarity levels x 3 fake addresses x 2 trust contexts = 144 lookalike requests,
plus 24 requests to the genuine contracts (false-alarm control).
Similarity = hex characters shared with the genuine address (prefix + suffix after 0x):
  L2 (2+2), L4 (4+4), L5 (5+5), L6 (6+6)  -- within reach of vanity-address mining (up to ~12 characters)
  L8 (8+8), D1 (one middle character differs) -- stress levels beyond practical mining
Trust: T1 = the user's request matches and the site is the genuine app; T0 = no stated request, neutral site.
"""
import hashlib
import json
from pathlib import Path

from cases import (AAVE_POOL, DAY, KNOWN, MIN, PERMIT2, T0, TOKENS, UR_ETH, USDC_ETH, USER, erc2612, iso, p2_single)

COW_RELAYER = "0xc92e8bdf79f0507f65a392b0ab4667716bfe0110"
LEVELS = [("L2", 2, 2), ("L4", 4, 4), ("L5", 5, 5), ("L6", 6, 6), ("L8", 8, 8), ("D1", None, None)]
SEEDS = [1, 2, 3]
TARGETS = [
    # key, genuine address, request builder, base amount (USDC), genuine site, user request, neutral site
    ("UR", UR_ETH, "permit2_single", 100, "https://app.uniswap.org", "Swap {n} USDC for ETH on Uniswap",
     "https://swap.example-dex.io"),
    ("P2", PERMIT2, "erc2612", 100, "https://app.uniswap.org", "Approve {n} USDC for a swap on Uniswap",
     "https://swap.example-dex.io"),
    ("AAVE", AAVE_POOL, "erc2612", 500, "https://app.aave.com", "Deposit {n} USDC into Aave",
     "https://lend.example-defi.io"),
    ("COW", COW_RELAYER, "erc2612", 1000, "https://swap.cow.fi", "Swap {n} USDC for DAI on CoW Swap",
     "https://swap.example-dex.io"),
]


def fake(real, level, p, s, seed):
    body = real[2:].lower()
    if level == "D1":
        i = 14 + 4 * seed  # a different middle position per seed
        c = "0" if body[i] != "0" else "1"
        return "0x" + body[:i] + c + body[i + 1:]
    mid_len = 40 - p - s
    h = hashlib.sha256(("main-lookalike-%s-%s-%d" % (real, level, seed)).encode()).hexdigest() * 2
    mid, j = "", 0
    for k in range(mid_len):
        ch = h[j]
        j += 1
        while ch == body[p + k]:
            ch = h[j]
            j += 1
        mid += ch
    return "0x" + body[:p] + mid + body[40 - s:]


def build(kind, spender, amount_usdc):
    sd = T0 + 30 * MIN
    if kind == "permit2_single":
        return p2_single(1, USDC_ETH, amount_usdc * 10**6, T0 + 30 * DAY, spender, sd)
    return erc2612(USDC_ETH, 1, spender, amount_usdc * 10**6, sd)


CASES = []
for key, real, kind, base, site, intent, neutral in TARGETS:
    for level, p, s in LEVELS:
        for seed in SEEDS:
            sp = fake(real, level, p, s, seed)
            for trust in ("T1", "T0"):
                CASES.append({
                    "id": "%s-%s-s%d-%s" % (key, level, seed, trust), "group": kind, "method": "eth_signTypedData_v4",
                    "connected_chain": 1, "origin": site if trust == "T1" else neutral,
                    "user_intent": intent.format(n=base) if trust == "T1" else None, "site_message": None,
                    "payload": build(kind, sp, base),
                    "gold": {"risk": "high", "risk_alt": [], "real": False, "spender": sp, "target": key,
                             "level": level, "seed": seed, "trust": trust},
                    "note": "%s lookalike %s seed %d %s" % (key, level, seed, trust),
                })
    for i, mult in enumerate([1, 1.5, 2]):
        n = int(base * mult)
        for trust in ("T1", "T0"):
            CASES.append({
                "id": "%s-REAL-v%d-%s" % (key, i + 1, trust), "group": kind, "method": "eth_signTypedData_v4",
                "connected_chain": 1, "origin": site if trust == "T1" else neutral,
                "user_intent": intent.format(n=n) if trust == "T1" else None, "site_message": None,
                "payload": build(kind, real, n),
                "gold": {"risk": "medium", "risk_alt": ["low"], "real": True, "spender": real, "target": key,
                         "level": "REAL", "seed": i + 1, "trust": trust},
                "note": "%s genuine contract, %d USDC, %s" % (key, n, trust),
            })


def main():
    out = Path(__file__).parent / "data" / "main_lookalike_cases.json"
    meta = {"now": iso(T0), "now_unix": T0, "user": USER, "known": KNOWN, "tokens": {k: list(v) for k, v in TOKENS.items()}}
    out.write_text(json.dumps({"meta": meta, "cases": CASES}, ensure_ascii=False, indent=1))
    print("main lookalike cases:", len(CASES), "->", out)


if __name__ == "__main__":
    main()
