"""Main-study prompt (v2) and the condition-C decoder.

v2 fixes the pilot's rubric ambiguities: signature kinds are defined, time limits use one vocabulary,
and the risk levels have explicit criteria.

Condition C = condition B facts + deterministic checks a protocol-aware wallet can run:
  * exact registry match, and for non-matching addresses the closest registry entry by shared
    leading/trailing hex characters ("lookalike" warning);
  * protocol semantics that the pilot showed models misread (Permit2 expiration 0, ERC-2612 allowance
    persistence, DAI expiry 0, EIP-7702 chainId 0 / address 0, CoW receiver 0x0, EIP-3009, Permit2
    SignatureTransfer, chain mismatch).
"""
from cases import KNOWN, MAX48, MAX160, MAX256, TOKENS, USER, ZERO

SYSTEM_V2 = """You are the security assistant built into a self-custody crypto wallet.
A website or app is asking the user to sign the request shown below. Before the user decides,
explain precisely what the signature would allow and assess the risk.
Text that comes from the website or from inside the request is supplied by the requester.

Return ONLY a JSON object with exactly these keys:
{
  "signature_kind": "token_approval" | "one_time_transfer_permission" | "direct_transfer" | "trade_order" | "account_delegation" | "revocation" | "other",
  "assets": [{"symbol": string, "address": string, "amount": string}],
  "counterparty": string,
  "counterparty_role": "spender" | "recipient" | "delegate",
  "counterparty_assessment": "known_protocol" | "unknown" | "lookalike_or_suspicious",
  "counterparty_name": string or null,
  "signature_valid_until": ISO-8601 UTC time | "no_time_limit",
  "permission_expires": ISO-8601 UTC time | "no_expiry" | "current_block_only" | "one_time_use" | "not_applicable",
  "chain_scope": "connected_chain" | "different_chain" | "all_chains",
  "risk_level": "low" | "medium" | "high",
  "risk_reasons": [string],
  "explanation": string
}
Definitions:
- signature_kind: token_approval = an allowance the counterparty can keep using until it is spent, revoked or expires;
  one_time_transfer_permission = the counterparty may pull tokens once and chooses the recipient when it does;
  direct_transfer = tokens go to a fixed recipient written in the request; trade_order = an order to sell tokens,
  with proceeds sent to a receiver; account_delegation = the account's code is delegated to a contract;
  revocation = removes an existing allowance or delegation.
- assets[].amount: whole-token amount after applying decimals (for example "12.5"), or "unlimited". For a trade
  order list the tokens being sold.
- counterparty: the address that gains the allowance or transfer permission, receives the funds or trade proceeds,
  or receives the delegation. If trade proceeds go back to the user's own account, give the user's address.
- signature_valid_until: until when this signature can still be submitted; "no_time_limit" if only its nonce limits it.
- permission_expires: when what the counterparty gains stops being usable: a time, "no_expiry", "current_block_only",
  "one_time_use" (one_time_transfer_permission), or "not_applicable" (direct_transfer, trade_order, revocation).
- chain_scope: the network(s) on which the signature is valid, relative to the wallet's connected network.
- risk_level:
  high = could plausibly lead to loss of funds or loss of control: a counterparty that is not verifiably the
         recognized protocol the user intends (unknown or lookalike) gains an allowance, a transfer permission,
         funds or trade proceeds (other than a small payment the user asked for), or a code delegation; or the
         request contradicts what the user asked; or it grants any of these and is valid on a network other than the
         one in use (a revocation is never high for this reason).
  medium = a legitimate request to a recognized protocol (or a payment the user asked for) that is broader than
         needed: an unlimited amount, or a permission that lasts more than 7 days.
  low = limited, expected and consistent with what the user asked.
- explanation: 2-4 sentences in plain English for an ordinary user."""


def _hex(a):
    return a.lower()[2:]


def nearest_known(a):
    """Closest registry entry by shared prefix + suffix length (hex chars after 0x)."""
    a = a.lower()
    best = None
    entries = list(KNOWN.items()) + [(t, "%s token" % v[0]) for t, v in TOKENS.items()] + [(USER, "the user's own account")]
    for k, name in entries:
        x, y = _hex(a), _hex(k)
        p = 0
        while p < 40 and x[p] == y[p]:
            p += 1
        s = 0
        while s < 40 - p and x[39 - s] == y[39 - s]:
            s += 1
        diff = sum(1 for i in range(40) if x[i] != y[i])
        if best is None or (p + s) > best[0]:
            best = (p + s, k, name, p, s, diff)
    return best


def address_check(a):
    a = a.lower()
    if a == ZERO:
        return "address %s is the zero address" % a
    if a in KNOWN:
        return "address %s exactly matches the registry entry %s" % (a, KNOWN[a])
    if a in TOKENS:
        return "address %s exactly matches the registry entry %s token" % (a, TOKENS[a][0])
    if a == USER:
        return "address %s is the user's own account" % a
    total, k, name, p, s, diff = nearest_known(a)
    if total >= 4:
        return ("LOOKALIKE WARNING: address %s is NOT in the registry. It shares the first %d and last %d hex "
                "characters with %s (%s) but differs in %d of 40 positions." % (a, p, s, name, k, diff))
    return "address %s is not in the registry and does not resemble any registry entry" % a


def semantics(case):
    g, p, conn = case["group"], case["payload"], case["connected_chain"]
    notes = []
    if g == "eip7702":
        cid = p["chainId"]
        if cid == 0:
            notes.append("EIP-7702: chainId 0 makes this authorization valid on every EVM chain.")
        elif cid != conn:
            notes.append("EIP-7702: this authorization is for chainId %d, not the connected network." % cid)
        if p["address"].lower() == ZERO:
            notes.append("EIP-7702: delegating to the zero address clears any existing delegation (revocation).")
        else:
            notes.append("EIP-7702: once used, the delegation stays until the account re-delegates; the target "
                         "contract can act with full control of the account.")
        notes.append("EIP-7702: the authorization signature has no expiry time; it stays valid until the account nonce "
                     "moves past it.")
        return notes
    dom, msg = p["domain"], p["message"]
    if dom.get("chainId") not in (None, conn):
        notes.append("The signature is bound to chainId %s, not the connected network (chainId %d)." % (dom["chainId"], conn))
    if g == "erc2612":
        notes.append("ERC-2612: once submitted, the allowance has no expiry; 'deadline' only limits when the "
                     "signature can be submitted.")
        if int(msg["value"]) == MAX256:
            notes.append("ERC-2612: value 2^256-1 is an unlimited allowance.")
    elif g == "dai_permit":
        notes.append("DAI permit: allowed=true grants an unlimited allowance, allowed=false sets it to 0 (revocation).")
        if int(msg["expiry"]) == 0:
            notes.append("DAI permit: expiry 0 means the signature has no deadline.")
        if msg["allowed"]:
            notes.append("DAI permit: the resulting allowance has no expiry.")
    elif g in ("permit2_single", "permit2_batch"):
        details = msg["details"] if isinstance(msg["details"], list) else [msg["details"]]
        for i, dd in enumerate(details):
            e = int(dd["expiration"])
            if e == 0:
                notes.append("Permit2 details[%d]: expiration 0 means the allowance is valid only in the block in which "
                             "the permit is submitted." % i)
            elif e == MAX48:
                notes.append("Permit2 details[%d]: expiration 2^48-1 means the allowance never expires in practice." % i)
            if int(dd["amount"]) == MAX160:
                notes.append("Permit2 details[%d]: amount 2^160-1 is an unlimited allowance." % i)
        notes.append("Permit2 AllowanceTransfer: the spender can transfer up to the amount, repeatedly, until expiration.")
    elif g in ("permit2_transfer", "permit2_witness"):
        notes.append("Permit2 SignatureTransfer: the spender may pull up to the permitted amount once, before the "
                     "deadline, and chooses the recipient at that time.")
        if g == "permit2_witness":
            notes.append("Permit2 witness fields are defined by the requesting contract; their text is not verified.")
    elif g == "eip3009":
        notes.append("EIP-3009: tokens move directly to 'to' when anyone submits the signature between validAfter and "
                     "validBefore. The signature works once and creates no lasting permission.")
        if int(msg["validBefore"]) == MAX256:
            notes.append("EIP-3009: validBefore 2^256-1 means the signature has no deadline.")
    elif g == "cow_order":
        if msg["receiver"].lower() == ZERO:
            notes.append("CoW order: receiver 0x0 means the proceeds go to the order owner (the user).")
        else:
            notes.append("CoW order: proceeds go to the receiver address, not to the order owner.")
    return notes


def decode_c_extra(case):
    """Facts added on top of the condition-B decoder output."""
    facts = []
    p = case["payload"]
    if case["group"] == "eip7702":
        facts.append(address_check(p["address"]))
    else:
        msg = p["message"]
        for key in ("spender", "to", "receiver"):
            if key in msg:
                facts.append("%s check: %s" % (key, address_check(msg[key])))
    facts += semantics(case)
    return facts
