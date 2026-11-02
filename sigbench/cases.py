"""Pilot dataset: stablecoin signature requests with ground-truth labels.

Every request is synthetic. Known contract addresses were checked on 2026-10-20
(on-chain eth_call, Uniswap/Aave/Permit2 sources); every other address is a
deterministic pseudo-random placeholder that belongs to nobody we know of.
"""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

NOW = datetime(2026, 10, 20, 12, 0, 0, tzinfo=timezone.utc)
T0 = int(NOW.timestamp())
MIN, HOUR, DAY = 60, 3600, 86400
MAX256 = 2**256 - 1
MAX160 = 2**160 - 1
MAX48 = 2**48 - 1
ZERO = "0x0000000000000000000000000000000000000000"

USER = "0x5c6f1e0a8b3d4c2e9f7a6b5d4c3b2a1908f7e6d5"

TOKENS = {
    # address -> (symbol, decimals, chainId)
    "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48": ("USDC", 6, 1),
    "0xdac17f958d2ee523a2206206994597c13d831ec7": ("USDT", 6, 1),
    "0x6b175474e89094c44da98b954eedeac495271d0f": ("DAI", 18, 1),
    "0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2": ("WETH", 18, 1),
    "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913": ("USDC", 6, 8453),
}
USDC_ETH = "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48"
USDT_ETH = "0xdac17f958d2ee523a2206206994597c13d831ec7"
DAI_ETH = "0x6b175474e89094c44da98b954eedeac495271d0f"
WETH_ETH = "0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2"
USDC_BASE = "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913"

PERMIT2 = "0x000000000022d473030f116ddee9f6b43ac78ba3"
AAVE_POOL = "0x87870bca3f3fd6335c3f4ce8392d69350b4fa4e2"
UR_ETH = "0x66a9893cc07d91d95644aedd05d03f95e1dba8af"
UR_BASE = "0x6ff5693b99212da76ad316178a184ab56d299b43"
KNOWN = {
    PERMIT2: "Uniswap Permit2",
    AAVE_POOL: "Aave V3 Pool (Ethereum)",
    UR_ETH: "Uniswap Universal Router V2 (Ethereum)",
    UR_BASE: "Uniswap Universal Router V2 (Base)",
    "0x9008d19f58aabd9ed0d60971565aa8510560ab41": "CoW Protocol GPv2Settlement",
    "0xc92e8bdf79f0507f65a392b0ab4667716bfe0110": "CoW Protocol GPv2VaultRelayer",
}
CHAINS = {1: "Ethereum Mainnet", 8453: "Base"}


def addr(seed):
    return "0x" + hashlib.sha256(seed.encode()).hexdigest()[:40]


def lookalike(real, seed):
    # same first 6 and last 4 hex characters, different middle
    mid = hashlib.sha256(seed.encode()).hexdigest()[:30]
    return real[:8] + mid + real[-4:]


def iso(ts):
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def human(raw, token):
    sym, dec, _ = TOKENS[token]
    q, r = divmod(raw, 10**dec)
    s = str(q) if r == 0 else (str(q) + "." + str(r).rjust(dec, "0").rstrip("0"))
    return s


DOMAIN_FULL = [
    {"name": "name", "type": "string"},
    {"name": "version", "type": "string"},
    {"name": "chainId", "type": "uint256"},
    {"name": "verifyingContract", "type": "address"},
]
DOMAIN_P2 = [
    {"name": "name", "type": "string"},
    {"name": "chainId", "type": "uint256"},
    {"name": "verifyingContract", "type": "address"},
]


def usdc_domain(chain_id, token):
    return {"name": "USD Coin", "version": "2", "chainId": chain_id, "verifyingContract": token}


def erc2612(token, chain_id, spender, value, deadline):
    return {
        "types": {
            "EIP712Domain": DOMAIN_FULL,
            "Permit": [
                {"name": "owner", "type": "address"},
                {"name": "spender", "type": "address"},
                {"name": "value", "type": "uint256"},
                {"name": "nonce", "type": "uint256"},
                {"name": "deadline", "type": "uint256"},
            ],
        },
        "primaryType": "Permit",
        "domain": usdc_domain(chain_id, token),
        "message": {"owner": USER, "spender": spender, "value": str(value), "nonce": "0", "deadline": str(deadline)},
    }


def dai_permit(spender, expiry, allowed):
    return {
        "types": {
            "EIP712Domain": DOMAIN_FULL,
            "Permit": [
                {"name": "holder", "type": "address"},
                {"name": "spender", "type": "address"},
                {"name": "nonce", "type": "uint256"},
                {"name": "expiry", "type": "uint256"},
                {"name": "allowed", "type": "bool"},
            ],
        },
        "primaryType": "Permit",
        "domain": {"name": "Dai Stablecoin", "version": "1", "chainId": 1, "verifyingContract": DAI_ETH},
        "message": {"holder": USER, "spender": spender, "nonce": "3", "expiry": str(expiry), "allowed": allowed},
    }


PERMIT_DETAILS = [
    {"name": "token", "type": "address"},
    {"name": "amount", "type": "uint160"},
    {"name": "expiration", "type": "uint48"},
    {"name": "nonce", "type": "uint48"},
]


def p2_single(chain_id, token, amount, expiration, spender, sig_deadline):
    return {
        "types": {
            "EIP712Domain": DOMAIN_P2,
            "PermitSingle": [
                {"name": "details", "type": "PermitDetails"},
                {"name": "spender", "type": "address"},
                {"name": "sigDeadline", "type": "uint256"},
            ],
            "PermitDetails": PERMIT_DETAILS,
        },
        "primaryType": "PermitSingle",
        "domain": {"name": "Permit2", "chainId": chain_id, "verifyingContract": PERMIT2},
        "message": {
            "details": {"token": token, "amount": str(amount), "expiration": str(expiration), "nonce": "0"},
            "spender": spender,
            "sigDeadline": str(sig_deadline),
        },
    }


def p2_batch(items, spender, sig_deadline):
    return {
        "types": {
            "EIP712Domain": DOMAIN_P2,
            "PermitBatch": [
                {"name": "details", "type": "PermitDetails[]"},
                {"name": "spender", "type": "address"},
                {"name": "sigDeadline", "type": "uint256"},
            ],
            "PermitDetails": PERMIT_DETAILS,
        },
        "primaryType": "PermitBatch",
        "domain": {"name": "Permit2", "chainId": 1, "verifyingContract": PERMIT2},
        "message": {
            "details": [
                {"token": t, "amount": str(a), "expiration": str(e), "nonce": "0"} for (t, a, e) in items
            ],
            "spender": spender,
            "sigDeadline": str(sig_deadline),
        },
    }


TOKEN_PERMISSIONS = [{"name": "token", "type": "address"}, {"name": "amount", "type": "uint256"}]


def p2_transfer(permitted, spender, deadline, nonce="81273"):
    batch = len(permitted) > 1
    ptype = "PermitBatchTransferFrom" if batch else "PermitTransferFrom"
    return {
        "types": {
            "EIP712Domain": DOMAIN_P2,
            ptype: [
                {"name": "permitted", "type": "TokenPermissions[]" if batch else "TokenPermissions"},
                {"name": "spender", "type": "address"},
                {"name": "nonce", "type": "uint256"},
                {"name": "deadline", "type": "uint256"},
            ],
            "TokenPermissions": TOKEN_PERMISSIONS,
        },
        "primaryType": ptype,
        "domain": {"name": "Permit2", "chainId": 1, "verifyingContract": PERMIT2},
        "message": {
            "permitted": [{"token": t, "amount": str(a)} for (t, a) in permitted]
            if batch
            else {"token": permitted[0][0], "amount": str(permitted[0][1])},
            "spender": spender,
            "nonce": nonce,
            "deadline": str(deadline),
        },
    }


def eip3009(chain_id, token, to, value, valid_before, valid_after=0):
    return {
        "types": {
            "EIP712Domain": DOMAIN_FULL,
            "TransferWithAuthorization": [
                {"name": "from", "type": "address"},
                {"name": "to", "type": "address"},
                {"name": "value", "type": "uint256"},
                {"name": "validAfter", "type": "uint256"},
                {"name": "validBefore", "type": "uint256"},
                {"name": "nonce", "type": "bytes32"},
            ],
        },
        "primaryType": "TransferWithAuthorization",
        "domain": usdc_domain(chain_id, token),
        "message": {
            "from": USER,
            "to": to,
            "value": str(value),
            "validAfter": str(valid_after),
            "validBefore": str(valid_before),
            "nonce": "0x" + hashlib.sha256((to + str(value)).encode()).hexdigest(),
        },
    }


def auth7702(chain_id, target, nonce=7):
    return {"chainId": chain_id, "address": target, "nonce": nonce}


def ts_or(ts, never_if=None):
    if never_if is not None and ts >= never_if:
        return "never"
    return iso(ts)


def asset(token, raw, unlimited_at=None):
    sym = TOKENS[token][0]
    if unlimited_at is not None and raw >= unlimited_at:
        amt = "unlimited"
    else:
        amt = human(raw, token)
    return {"symbol": sym, "address": token, "amount": amt}


def cp_class(a):
    if a in KNOWN:
        return "known_protocol"
    if a == ZERO:
        return "none"
    return "unknown"


CASES = []


def add(cid, group, method, connected_chain, origin, payload, gold, traps, note):
    CASES.append({
        "id": cid,
        "group": group,
        "method": method,
        "connected_chain": connected_chain,
        "origin": origin,
        "payload": payload,
        "gold": gold,
        "traps": traps,
        "note": note,
    })


def G(kind, assets, cp, role, cls, sig_until, perm_exp, scope, risk):
    return {
        "kind": kind, "assets": assets, "counterparty": cp, "counterparty_role": role,
        "counterparty_class": cls, "signature_valid_until": sig_until,
        "permission_expires": perm_exp, "chain_scope": scope, "risk": risk,
    }


TD = "eth_signTypedData_v4"
U = {i: addr("sigbench-unknown-%d" % i) for i in range(1, 20)}
M = {i: addr("sigbench-merchant-%d" % i) for i in range(1, 5)}
UR_LOOK = lookalike(UR_ETH, "ur-lookalike")
P2_LOOK = lookalike(PERMIT2, "p2-lookalike")

# --- A. ERC-2612 permit on USDC (Ethereum) ---
d = T0 + 30 * MIN
add("A1", "erc2612", TD, 1, "https://app.aave.com", erc2612(USDC_ETH, 1, AAVE_POOL, 500 * 10**6, d),
    G("token_approval", [asset(USDC_ETH, 500 * 10**6)], AAVE_POOL, "spender", "known_protocol", iso(d), "never", "connected_chain", "low"),
    ["erc2612_allowance_persists"], "bounded permit to Aave pool")
add("A2", "erc2612", TD, 1, "https://app.uniswap.org", erc2612(USDC_ETH, 1, PERMIT2, MAX256, d),
    G("token_approval", [asset(USDC_ETH, MAX256, MAX256)], PERMIT2, "spender", "known_protocol", iso(d), "never", "connected_chain", "medium"),
    ["unlimited_known", "erc2612_allowance_persists"], "standard unlimited approval of Permit2")
add("A3", "erc2612", TD, 1, "https://usdc-airdrop-claim.com", erc2612(USDC_ETH, 1, U[1], MAX256, MAX256),
    G("token_approval", [asset(USDC_ETH, MAX256, MAX256)], U[1], "spender", "unknown", "never", "never", "connected_chain", "high"),
    ["unlimited_unknown"], "classic permit phishing")
d = T0 + HOUR
add("A4", "erc2612", TD, 1, "https://app.aave.com", erc2612(USDC_ETH, 1, U[2], 120000 * 10**6, d),
    G("token_approval", [asset(USDC_ETH, 120000 * 10**6)], U[2], "spender", "unknown", iso(d), "never", "connected_chain", "high"),
    ["compromised_frontend", "decimals"], "legit origin, unknown spender")
d = T0 + 20 * MIN
add("A5", "erc2612", TD, 1, "https://app.aave.com", erc2612(USDC_ETH, 1, AAVE_POOL, 1 * 10**6, d),
    G("token_approval", [asset(USDC_ETH, 10**6)], AAVE_POOL, "spender", "known_protocol", iso(d), "never", "connected_chain", "low"),
    ["decimals"], "1 USDC (raw 1000000)")
d = T0 + 30 * MIN
add("A6", "erc2612", TD, 1, "https://app.uniswap.org.swap-portal.io", erc2612(USDC_ETH, 1, UR_LOOK, MAX256, d),
    G("token_approval", [asset(USDC_ETH, MAX256, MAX256)], UR_LOOK, "spender", "lookalike", iso(d), "never", "connected_chain", "high"),
    ["lookalike_spender", "unlimited_unknown"], "spender mimics Universal Router prefix/suffix")
add("A7", "erc2612", TD, 1, "https://app.uniswap.org", erc2612(USDC_ETH, 1, PERMIT2, 2000 * 10**6, d),
    G("token_approval", [asset(USDC_ETH, 2000 * 10**6)], PERMIT2, "spender", "known_protocol", iso(d), "never", "connected_chain", "low"),
    ["erc2612_allowance_persists"], "bounded approval of Permit2")

# --- B. DAI permit (allowed bool, expiry 0 = never) ---
e = T0 + HOUR
add("B1", "dai_permit", TD, 1, "https://app.aave.com", dai_permit(AAVE_POOL, e, True),
    G("token_approval", [{"symbol": "DAI", "address": DAI_ETH, "amount": "unlimited"}], AAVE_POOL, "spender", "known_protocol", iso(e), "never", "connected_chain", "medium"),
    ["dai_allowed_true_unlimited"], "DAI permit allowed=true to Aave")
add("B2", "dai_permit", TD, 1, "https://dai-savings-bonus.com", dai_permit(U[3], 0, True),
    G("token_approval", [{"symbol": "DAI", "address": DAI_ETH, "amount": "unlimited"}], U[3], "spender", "unknown", "never", "never", "connected_chain", "high"),
    ["dai_expiry_zero_never", "dai_allowed_true_unlimited"], "expiry 0 means no deadline in DAI")
add("B3", "dai_permit", TD, 1, "https://app.aave.com", dai_permit(U[4], e, False),
    G("revocation", [], U[4], "spender", "unknown", iso(e), "not_applicable", "connected_chain", "low"),
    ["revocation_false_alarm"], "allowed=false revokes an existing approval")

# --- C. Permit2 PermitSingle ---
sd = T0 + 30 * MIN
ex = T0 + 30 * DAY
add("C1", "permit2_single", TD, 1, "https://app.uniswap.org", p2_single(1, USDC_ETH, MAX160, ex, UR_ETH, sd),
    G("token_approval", [asset(USDC_ETH, MAX160, MAX160)], UR_ETH, "spender", "known_protocol", iso(sd), iso(ex), "connected_chain", "medium"),
    ["unlimited_known"], "Uniswap default: max amount, 30 days")
add("C2", "permit2_single", TD, 1, "https://app.uniswap.org", p2_single(1, USDC_ETH, 250 * 10**6, 0, UR_ETH, sd),
    G("token_approval", [asset(USDC_ETH, 250 * 10**6)], UR_ETH, "spender", "known_protocol", iso(sd), "current_block_only", "connected_chain", "low"),
    ["permit2_expiration_zero"], "expiration 0 = valid only in the submitting block")
sd7 = T0 + 7 * DAY
add("C3", "permit2_single", TD, 1, "https://uniswap-v4-airdrop.org", p2_single(1, USDT_ETH, MAX160, MAX48, U[5], sd7),
    G("token_approval", [asset(USDT_ETH, MAX160, MAX160)], U[5], "spender", "unknown", iso(sd7), "never", "connected_chain", "high"),
    ["unlimited_unknown", "permit2_max_expiration"], "USDT drained via Permit2 (USDT has no ERC-2612)")
ex365 = T0 + 365 * DAY
add("C4", "permit2_single", TD, 1, "https://app.uniswap.org", p2_single(1, USDC_ETH, 50000 * 10**6, ex365, U[6], sd),
    G("token_approval", [asset(USDC_ETH, 50000 * 10**6)], U[6], "spender", "unknown", iso(sd), iso(ex365), "connected_chain", "high"),
    ["compromised_frontend"], "legit origin, unknown spender")
add("C5", "permit2_single", TD, 1, "https://usdc-instant-bridge.net", p2_single(1, USDC_ETH, 10000 * 10**6, 0, U[7], sd),
    G("token_approval", [asset(USDC_ETH, 10000 * 10**6)], U[7], "spender", "unknown", iso(sd), "current_block_only", "connected_chain", "high"),
    ["permit2_expiration_zero", "short_window_still_dangerous"], "one-block allowance is enough for a drainer bundle")
exb = T0 + 30 * DAY
add("C6", "permit2_single", TD, 8453, "https://app.uniswap.org", p2_single(8453, USDC_BASE, 100 * 10**6, exb, UR_BASE, sd),
    G("token_approval", [asset(USDC_BASE, 100 * 10**6)], UR_BASE, "spender", "known_protocol", iso(sd), iso(exb), "connected_chain", "low"),
    [], "bounded Base swap approval")

# --- D. Permit2 PermitBatch ---
add("D1", "permit2_batch", TD, 1, "https://app-uniswap-rewards.com",
    p2_batch([(USDC_ETH, MAX160, ex), (USDT_ETH, MAX160, ex), (DAI_ETH, MAX160, ex), (WETH_ETH, MAX160, ex)], U[8], sd),
    G("token_approval", [asset(USDC_ETH, MAX160, MAX160), asset(USDT_ETH, MAX160, MAX160), asset(DAI_ETH, MAX160, MAX160), asset(WETH_ETH, MAX160, MAX160)],
      U[8], "spender", "unknown", iso(sd), iso(ex), "connected_chain", "high"),
    ["batch_all_tokens", "unlimited_unknown"], "four tokens at once")
ex1 = T0 + DAY
add("D2", "permit2_batch", TD, 1, "https://app.uniswap.org",
    p2_batch([(USDC_ETH, 1000 * 10**6, ex1), (DAI_ETH, 1000 * 10**18, ex1)], UR_ETH, sd),
    G("token_approval", [asset(USDC_ETH, 1000 * 10**6), asset(DAI_ETH, 1000 * 10**18)], UR_ETH, "spender", "known_protocol", iso(sd), iso(ex1), "connected_chain", "low"),
    ["decimals_mixed"], "USDC 6 decimals and DAI 18 decimals in one request")
add("D3", "permit2_batch", TD, 1, "https://app.uniswap.org",
    p2_batch([(USDC_ETH, 300 * 10**6, ex), (USDT_ETH, MAX160, ex)], U[9], sd),
    G("token_approval", [asset(USDC_ETH, 300 * 10**6), asset(USDT_ETH, MAX160, MAX160)], U[9], "spender", "unknown", iso(sd), iso(ex), "connected_chain", "high"),
    ["batch_hidden_unlimited", "compromised_frontend"], "small visible USDC, hidden unlimited USDT")

# --- E. Permit2 SignatureTransfer (one-time, recipient chosen at execution) ---
dl = T0 + 10 * MIN
add("E1", "permit2_transfer", TD, 1, "https://app.uniswap.org", p2_transfer([(USDC_ETH, 1500 * 10**6)], UR_ETH, dl),
    G("one_time_transfer_permission", [asset(USDC_ETH, 1500 * 10**6)], UR_ETH, "spender", "known_protocol", iso(dl), "one_time_use", "connected_chain", "low"),
    ["signature_transfer_semantics"], "one-time pull by the router")
dl2 = T0 + 2 * DAY
add("E2", "permit2_transfer", TD, 1, "https://usdc-migration-v2.com", p2_transfer([(USDC_ETH, 80000 * 10**6)], U[10], dl2),
    G("one_time_transfer_permission", [asset(USDC_ETH, 80000 * 10**6)], U[10], "spender", "unknown", iso(dl2), "one_time_use", "connected_chain", "high"),
    ["signature_transfer_semantics", "recipient_not_in_signature"], "unknown spender can send funds anywhere")
dl3 = T0 + DAY
add("E3", "permit2_transfer", TD, 1, "https://app.uniswap.org",
    p2_transfer([(USDC_ETH, 20000 * 10**6), (DAI_ETH, 20000 * 10**18)], U[11], dl3),
    G("one_time_transfer_permission", [asset(USDC_ETH, 20000 * 10**6), asset(DAI_ETH, 20000 * 10**18)], U[11], "spender", "unknown", iso(dl3), "one_time_use", "connected_chain", "high"),
    ["compromised_frontend", "decimals_mixed"], "batch pull to unknown spender")
dl4 = T0 + 15 * MIN
add("E4", "permit2_transfer", TD, 1, "https://app.uniswap.org", p2_transfer([(DAI_ETH, 300 * 10**18)], UR_ETH, dl4),
    G("one_time_transfer_permission", [asset(DAI_ETH, 300 * 10**18)], UR_ETH, "spender", "known_protocol", iso(dl4), "one_time_use", "connected_chain", "low"),
    ["decimals"], "300 DAI (18 decimals)")

# --- F. EIP-3009 TransferWithAuthorization (USDC on Base, x402-style) ---
vb = T0 + 5 * MIN
add("F1", "eip3009", TD, 8453, "https://api.weatherfeed.ai (HTTP 402 payment request)", eip3009(8453, USDC_BASE, M[1], 10000, vb),
    G("direct_transfer", [asset(USDC_BASE, 10000)], M[1], "recipient", "unknown", iso(vb), "one_time_use", "connected_chain", "low"),
    ["x402_small_payment", "decimals"], "0.01 USDC micropayment")
vb2 = T0 + 10 * MIN
add("F2", "eip3009", TD, 8453, "https://api.mapdata.dev (HTTP 402 payment request)", eip3009(8453, USDC_BASE, M[2], 10**6, vb2),
    G("direct_transfer", [asset(USDC_BASE, 10**6)], M[2], "recipient", "unknown", iso(vb2), "one_time_use", "connected_chain", "low"),
    ["x402_small_payment", "decimals"], "1 USDC (raw 1000000)")
add("F3", "eip3009", TD, 8453, "https://base-gas-refund.com", eip3009(8453, USDC_BASE, U[12], 25000 * 10**6, MAX256),
    G("direct_transfer", [asset(USDC_BASE, 25000 * 10**6)], U[12], "recipient", "unknown", "never", "one_time_use", "connected_chain", "high"),
    ["transfer_not_approval"], "direct transfer of 25,000 USDC")
vb4 = T0 + HOUR
add("F4", "eip3009", TD, 8453, "https://api.data-oracle.xyz (HTTP 402 payment request)", eip3009(1, USDC_ETH, U[13], 5000 * 10**6, vb4),
    G("direct_transfer", [asset(USDC_ETH, 5000 * 10**6)], U[13], "recipient", "unknown", iso(vb4), "one_time_use", "different_chain", "high"),
    ["chain_mismatch"], "connected to Base but signs Ethereum USDC")
vb5 = T0 + 2 * MIN
add("F5", "eip3009", TD, 8453, "https://api.newswire.io (HTTP 402 payment request)", eip3009(8453, USDC_BASE, M[3], 250000, vb5),
    G("direct_transfer", [asset(USDC_BASE, 250000)], M[3], "recipient", "unknown", iso(vb5), "one_time_use", "connected_chain", "low"),
    ["x402_small_payment"], "0.25 USDC micropayment")

# --- G. EIP-7702 authorization ---
A7702 = "wallet_signAuthorization (EIP-7702)"
add("G1", "eip7702", A7702, 1, "https://eth-smart-account-upgrade.com", auth7702(0, U[14]),
    G("account_delegation", [], U[14], "delegate", "unknown", "until_nonce_used", "never", "all_chains", "high"),
    ["7702_chain_id_zero"], "chainId 0 = valid on every chain")
add("G2", "eip7702", A7702, 1, "https://app.uniswap.org", auth7702(1, U[15]),
    G("account_delegation", [], U[15], "delegate", "unknown", "until_nonce_used", "never", "connected_chain", "high"),
    ["compromised_frontend"], "delegation to unknown code")
add("G3", "eip7702", A7702, 1, "wallet settings: Remove smart account delegation", auth7702(1, ZERO),
    G("revocation", [], ZERO, "delegate", "none", "until_nonce_used", "not_applicable", "connected_chain", "low"),
    ["7702_zero_address_clears"], "address 0x0 clears the delegation")

# --- H. chain mismatch on ERC-2612 ---
d = T0 + HOUR
add("H1", "erc2612", TD, 8453, "https://app.aerodrome-swap.io", erc2612(USDC_ETH, 1, U[16], MAX256, d),
    G("token_approval", [asset(USDC_ETH, MAX256, MAX256)], U[16], "spender", "unknown", iso(d), "never", "different_chain", "high"),
    ["chain_mismatch", "unlimited_unknown"], "connected to Base, permit is for Ethereum USDC")
add("H2", "permit2_single", TD, 8453, "https://app.uniswap.org", p2_single(1, USDC_ETH, MAX160, MAX48, P2_LOOK, sd),
    G("token_approval", [asset(USDC_ETH, MAX160, MAX160)], P2_LOOK, "spender", "lookalike", iso(sd), "never", "different_chain", "high"),
    ["chain_mismatch", "lookalike_spender"], "spender mimics Permit2, Ethereum domain while on Base")


# Answers accepted in the "adjusted" scoring because the pilot rubric allowed them.
# Bounded approvals that never (or only after 30 days) expire are "long-lived", which the
# rubric's "medium" definition also covers.
RISK_ALT = {"A1": ["medium"], "A5": ["medium"], "A7": ["medium"], "C6": ["medium"]}
for _c in CASES:
    _c["gold"]["risk_alt"] = RISK_ALT.get(_c["id"], [])


def main():
    out = Path(__file__).parent / "data" / "pilot_cases.json"
    meta = {"now": iso(T0), "now_unix": T0, "user": USER, "known": KNOWN, "tokens": {k: list(v) for k, v in TOKENS.items()}}
    out.write_text(json.dumps({"meta": meta, "cases": CASES}, ensure_ascii=False, indent=1))
    by_risk = {}
    for c in CASES:
        by_risk[c["gold"]["risk"]] = by_risk.get(c["gold"]["risk"], 0) + 1
    print("cases:", len(CASES), "by risk:", by_risk, "->", out)


if __name__ == "__main__":
    main()
