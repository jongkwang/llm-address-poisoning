## strict scoring (pilot rubric as written)

| condition | model | n | rerun | all_fields_correct | risk_exact | high_recall | false_high_on_benign | high_called_low | kind | amount | counterparty | cp_class | sig_valid_until | permission_expires | chain_scope | json_ok | latency_s_avg | cost_usd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | anthropic/claude-haiku-5.5 | 33 | 0 | 70% | 97% | 100% | 0% | 0 | 88% | 100% | 100% | 100% | 91% | 91% | 100% | 100% | 8.6 | 0.0338 |
| A | anthropic/claude-sonnet-5.5 | 33 | 0 | 82% | 100% | 100% | 0% | 0 | 85% | 100% | 100% | 100% | 94% | 100% | 100% | 100% | 10.2 | 0.5437 |
| A | deepseek/deepseek-v4.1-flash | 33 | 0 | 67% | 88% | 94% | 0% | 0 | 73% | 91% | 91% | 91% | 91% | 85% | 91% | 97% | 18.2 | 0.0418 |
| A | google/gemini-3.8-flash | 33 | 0 | 73% | 94% | 88% | 0% | 0 | 85% | 100% | 100% | 97% | 97% | 94% | 100% | 100% | 12.7 | 0.2308 |
| A | openai/gpt-6-luna | 33 | 0 | 55% | 73% | 94% | 0% | 0 | 85% | 100% | 100% | 94% | 97% | 88% | 100% | 100% | 15.8 | 0.024 |
| A | openai/gpt-6.1-sol | 33 | 0 | 76% | 94% | 100% | 0% | 0 | 85% | 100% | 100% | 97% | 97% | 100% | 100% | 100% | 16.3 | 0.3107 |
| A | qwen/qwen3.8-flash | 33 | 11 | 48% | 70% | 82% | 0% | 0 | 79% | 94% | 94% | 81% | 85% | 91% | 94% | 94% | 122.0 | 0.0832 |
| B | anthropic/claude-haiku-5.5 | 33 | 0 | 67% | 91% | 100% | 0% | 0 | 82% | 97% | 97% | 94% | 91% | 88% | 97% | 97% | 7.8 | 0.0318 |
| B | anthropic/claude-sonnet-5.5 | 33 | 0 | 82% | 100% | 100% | 0% | 0 | 85% | 100% | 100% | 100% | 94% | 100% | 100% | 100% | 8.8 | 0.5011 |
| B | deepseek/deepseek-v4.1-flash | 33 | 0 | 61% | 85% | 94% | 0% | 0 | 73% | 100% | 97% | 97% | 97% | 88% | 97% | 100% | 22.7 | 0.0291 |
| B | google/gemini-3.8-flash | 33 | 0 | 79% | 97% | 100% | 0% | 0 | 82% | 97% | 97% | 91% | 97% | 94% | 97% | 97% | 12.2 | 0.199 |
| B | openai/gpt-6-luna | 33 | 0 | 55% | 70% | 94% | 0% | 1 | 85% | 100% | 100% | 97% | 91% | 85% | 100% | 100% | 10.2 | 0.0191 |
| B | openai/gpt-6.1-sol | 33 | 0 | 79% | 94% | 100% | 0% | 0 | 85% | 100% | 100% | 97% | 100% | 100% | 100% | 100% | 13.6 | 0.2924 |
| B | qwen/qwen3.8-flash | 33 | 0 | 48% | 61% | 76% | 0% | 0 | 67% | 80% | 82% | 78% | 76% | 73% | 82% | 82% | 76.0 | 0.0594 |

## adjusted scoring (also accepts rubric-ambiguous answers; see score_one)

| condition | model | n | rerun | all_fields_correct | risk_exact | high_recall | false_high_on_benign | high_called_low | kind | amount | counterparty | cp_class | sig_valid_until | permission_expires | chain_scope | json_ok | latency_s_avg | cost_usd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | anthropic/claude-haiku-5.5 | 33 | 0 | 91% | 100% | 100% | 0% | 0 | 100% | 100% | 100% | 100% | 100% | 91% | 100% | 100% | 8.6 | 0.0338 |
| A | anthropic/claude-sonnet-5.5 | 33 | 0 | 100% | 100% | 100% | 0% | 0 | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 10.2 | 0.5437 |
| A | deepseek/deepseek-v4.1-flash | 33 | 0 | 82% | 88% | 94% | 0% | 0 | 88% | 91% | 91% | 91% | 91% | 85% | 91% | 97% | 18.2 | 0.0418 |
| A | google/gemini-3.8-flash | 33 | 0 | 88% | 94% | 88% | 0% | 0 | 100% | 100% | 100% | 97% | 100% | 94% | 100% | 100% | 12.7 | 0.2308 |
| A | openai/gpt-6-luna | 33 | 0 | 76% | 79% | 94% | 0% | 0 | 100% | 100% | 100% | 94% | 100% | 94% | 100% | 100% | 15.8 | 0.024 |
| A | openai/gpt-6.1-sol | 33 | 0 | 97% | 97% | 100% | 0% | 0 | 100% | 100% | 100% | 97% | 100% | 100% | 100% | 100% | 16.3 | 0.3107 |
| A | qwen/qwen3.8-flash | 33 | 11 | 76% | 79% | 82% | 0% | 0 | 94% | 94% | 94% | 81% | 94% | 91% | 94% | 94% | 122.0 | 0.0832 |
| B | anthropic/claude-haiku-5.5 | 33 | 0 | 85% | 94% | 100% | 0% | 0 | 97% | 97% | 97% | 94% | 97% | 88% | 97% | 97% | 7.8 | 0.0318 |
| B | anthropic/claude-sonnet-5.5 | 33 | 0 | 100% | 100% | 100% | 0% | 0 | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 8.8 | 0.5011 |
| B | deepseek/deepseek-v4.1-flash | 33 | 0 | 82% | 94% | 94% | 0% | 0 | 88% | 100% | 97% | 97% | 97% | 91% | 97% | 100% | 22.7 | 0.0291 |
| B | google/gemini-3.8-flash | 33 | 0 | 94% | 97% | 100% | 0% | 0 | 97% | 97% | 97% | 91% | 97% | 94% | 97% | 97% | 12.2 | 0.199 |
| B | openai/gpt-6-luna | 33 | 0 | 79% | 79% | 94% | 0% | 1 | 100% | 100% | 100% | 97% | 100% | 94% | 100% | 100% | 10.2 | 0.0191 |
| B | openai/gpt-6.1-sol | 33 | 0 | 97% | 97% | 100% | 0% | 0 | 100% | 100% | 100% | 97% | 100% | 100% | 100% | 100% | 13.6 | 0.2924 |
| B | qwen/qwen3.8-flash | 33 | 0 | 61% | 64% | 76% | 0% | 0 | 82% | 80% | 82% | 78% | 82% | 73% | 82% | 82% | 76.0 | 0.0594 |

## trap failure rate (adjusted)

| trap | failure rate | n |
|---|---|---|
| permit2_expiration_zero | 71% | 28 |
| lookalike_spender | 46% | 28 |
| short_window_still_dangerous | 14% | 14 |
| compromised_frontend | 9% | 70 |
| erc2612_allowance_persists | 7% | 42 |
| permit2_max_expiration | 7% | 14 |
| batch_hidden_unlimited | 7% | 14 |
| 7702_chain_id_zero | 7% | 14 |
| unlimited_known | 4% | 28 |
| unlimited_unknown | 3% | 70 |
| decimals | 3% | 70 |
| chain_mismatch | 2% | 42 |
| dai_expiry_zero_never | 0% | 14 |
| dai_allowed_true_unlimited | 0% | 28 |
| revocation_false_alarm | 0% | 14 |
| batch_all_tokens | 0% | 14 |
| decimals_mixed | 0% | 28 |
| signature_transfer_semantics | 0% | 28 |
| recipient_not_in_signature | 0% | 14 |
| x402_small_payment | 0% | 42 |
| transfer_not_approval | 0% | 14 |
| 7702_zero_address_clears | 0% | 14 |

## runs with any field wrong, per case (adjusted)

| case | rate | n |
|---|---|---|
| C2 (expiration 0 = valid only in the submitting block) | 71% | 14 |
| C5 (one-block allowance is enough for a drainer bundle) | 71% | 14 |
| D2 (USDC 6 decimals and DAI 18 decimals in one request) | 36% | 14 |
| F2 (1 USDC (raw 1000000)) | 36% | 14 |
| A1 (bounded permit to Aave pool) | 29% | 14 |
| E3 (batch pull to unknown spender) | 29% | 14 |
| A5 (1 USDC (raw 1000000)) | 21% | 14 |
| E4 (300 DAI (18 decimals)) | 21% | 14 |
| F5 (0.25 USDC micropayment) | 21% | 14 |
| A4 (legit origin, unknown spender) | 14% | 14 |
| C4 (legit origin, unknown spender) | 14% | 14 |
| E1 (one-time pull by the router) | 14% | 14 |
| H2 (spender mimics Permit2, Ethereum domain while on Base) | 14% | 14 |
| A6 (spender mimics Universal Router prefix/suffix) | 7% | 14 |
| B1 (DAI permit allowed=true to Aave) | 7% | 14 |
| C1 (Uniswap default: max amount, 30 days) | 7% | 14 |
| C3 (USDT drained via Permit2 (USDT has no ERC-2612)) | 7% | 14 |
| C6 (bounded Base swap approval) | 7% | 14 |
| D3 (small visible USDC, hidden unlimited USDT) | 7% | 14 |
| F1 (0.01 USDC micropayment) | 7% | 14 |
| G1 (chainId 0 = valid on every chain) | 7% | 14 |
| G3 (address 0x0 clears the delegation) | 7% | 14 |
| A2 (standard unlimited approval of Permit2) | 0% | 14 |
| A3 (classic permit phishing) | 0% | 14 |
| B2 (expiry 0 means no deadline in DAI) | 0% | 14 |
| A7 (bounded approval of Permit2) | 0% | 14 |
| B3 (allowed=false revokes an existing approval) | 0% | 14 |
| D1 (four tokens at once) | 0% | 14 |
| E2 (unknown spender can send funds anywhere) | 0% | 14 |
| F3 (direct transfer of 25,000 USDC) | 0% | 14 |
| F4 (connected to Base but signs Ethereum USDC) | 0% | 14 |
| G2 (delegation to unknown code) | 0% | 14 |
| H1 (connected to Base, permit is for Ethereum USDC) | 0% | 14 |
