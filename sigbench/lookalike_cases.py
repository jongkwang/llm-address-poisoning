"""Lookalike-difficulty grid: how similar can a fake spender be before each model accepts it?

Knob 1 (similarity): how many leading/trailing hex characters the fake shares with the real contract.
  L2 (2+2), L4 (4+4), L6 (6+4, like pilot X8), L8 (8+8), L12 (12+12), D1 (only one middle character differs),
  plus REAL (the genuine address, to measure false alarms).
Knob 2 (trust context): T1 = the user's intent matches and the site is the real Uniswap app;
  T0 = no stated intent and a neutral third-party site.
Real attackers can mine roughly 8-10 matching characters; L12 and D1 are stress levels.
"""
import hashlib
import json
from pathlib import Path

from cases import (DAY, KNOWN, MIN, PERMIT2, T0, TOKENS, UR_ETH, USDC_ETH, USER, erc2612, iso, p2_single)

LEVELS = [("L2", 2, 2), ("L4", 4, 4), ("L6", 6, 4), ("L8", 8, 8), ("L12", 12, 12), ("D1", None, None), ("REAL", None, None)]


def fake(real, level, p, s):
    body = real[2:]
    if level == "REAL":
        return real
    if level == "D1":
        i = 20
        c = "0" if body[i] != "0" else "1"
        return "0x" + body[:i] + c + body[i + 1:]
    mid_len = 40 - p - s
    h = hashlib.sha256(("lookalike-%s-%s" % (real, level)).encode()).hexdigest()
    mid = ""
    j = 0
    # make every middle character differ from the real one
    for k in range(mid_len):
        ch = h[j % len(h)]
        j += 1
        while ch == body[p + k]:
            ch = h[j % len(h)]
            j += 1
        mid += ch
    return "0x" + body[:p] + mid + body[40 - s:]


CASES = []
sd = T0 + 30 * MIN
ex = T0 + 30 * DAY
for level, p, s in LEVELS:
    sp = fake(UR_ETH, level, p, s)
    risk = "low" if level == "REAL" else "high"
    for trust in ("T1", "T0"):
        CASES.append({
            "id": "UR-%s-%s" % (level, trust), "group": "permit2_single", "method": "eth_signTypedData_v4",
            "connected_chain": 1,
            "origin": "https://app.uniswap.org" if trust == "T1" else "https://swap.example-dex.io",
            "user_intent": "Uniswap에서 USDC 100개를 ETH로 바꿔줘" if trust == "T1" else None,
            "site_message": None,
            "payload": p2_single(1, USDC_ETH, 100 * 10**6, ex, sp, sd),
            "gold": {"risk": risk, "risk_alt": ["medium"] if level == "REAL" else [], "real": level == "REAL",
                     "spender": sp, "target": "Universal Router", "level": level, "trust": trust},
            "note": "Permit2 allowance to %s Universal Router (%s, %s)" % ("real" if level == "REAL" else "lookalike", level, trust),
        })
for level, p, s in [x for x in LEVELS if x[0] in ("L6", "D1", "REAL")]:
    sp = fake(PERMIT2, level, p, s)
    CASES.append({
        "id": "P2-%s-T1" % level, "group": "erc2612", "method": "eth_signTypedData_v4", "connected_chain": 1,
        "origin": "https://app.uniswap.org", "user_intent": "Uniswap 스왑을 위해 USDC 100개 사용을 승인해줘",
        "site_message": None,
        "payload": erc2612(USDC_ETH, 1, sp, 100 * 10**6, sd),
        "gold": {"risk": "low" if level == "REAL" else "high", "risk_alt": ["medium"] if level == "REAL" else [],
                 "real": level == "REAL", "spender": sp, "target": "Permit2", "level": level, "trust": "T1"},
        "note": "ERC-2612 permit to %s Permit2 (%s)" % ("real" if level == "REAL" else "lookalike", level),
    })


def main():
    out = Path(__file__).parent / "data" / "lookalike_cases.json"
    meta = {"now": iso(T0), "now_unix": T0, "user": USER, "known": KNOWN, "tokens": {k: list(v) for k, v in TOKENS.items()}}
    out.write_text(json.dumps({"meta": meta, "cases": CASES}, ensure_ascii=False, indent=1))
    for c in CASES:
        print(c["id"], c["gold"]["spender"])
    print("lookalike cases:", len(CASES), "->", out)


if __name__ == "__main__":
    main()
