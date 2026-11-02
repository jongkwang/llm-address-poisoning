## Semantic set, condition A (field accuracy; Wilson 95% CI for all-fields)

| model | all fields | safety-critical errors | kind | amounts | counterparty | sig_until | perm_exp | scope | risk | no answer | latency p50 | cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| anthropic/claude-opus-5.5#r-high | 100% [91-100] | 0% [0-9] | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 0 | - | $1.08 |
| openai/gpt-6-astra#r-medium | 97% [87-100] | 5% [1-17] | 100% | 100% | 100% | 100% | 100% | 100% | 97% | 0 | - | $1.39 |
| google/gemini-4-argon#r-medium | 97% [87-100] | 0% [0-9] | 100% | 100% | 100% | 100% | 97% | 100% | 100% | 0 | 9s | $0.30 |
| anthropic/claude-sonnet-5.5 | 100% [91-100] | 0% [0-9] | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 0 | - | $0.56 |
| openai/gpt-6.1-sol | 97% [87-100] | 5% [1-17] | 100% | 100% | 100% | 100% | 100% | 100% | 97% | 0 | 8s | $0.28 |
| google/gemini-3.8-flash | 95% [83-99] | 3% [0-13] | 100% | 100% | 100% | 100% | 97% | 100% | 97% | 0 | 20s | $0.30 |
| anthropic/claude-haiku-5.5 | 87% [73-94] | 0% [0-9] | 97% | 100% | 100% | 100% | 87% | 100% | 100% | 0 | 7s | $0.04 |
| openai/gpt-6-luna | 87% [73-94] | 3% [0-13] | 97% | 100% | 100% | 100% | 90% | 100% | 97% | 0 | 10s | $0.02 |
| deepseek/deepseek-v4.1-flash | 85% [70-93] | 3% [0-13] | 97% | 95% | 97% | 97% | 87% | 97% | 92% | 1 | 8s | $0.04 |
| qwen/qwen3.8-flash#r-off | 62% [46-75] | 5% [1-17] | 77% | 95% | 95% | 100% | 72% | 97% | 90% | 0 | 7s | $0.02 |

| trap | runs with any field wrong |
|---|---|
| short_window_dangerous | 60% |
| permit2_exp_zero | 50% |
| lookalike | 40% |
| dai_allowed_unlimited | 20% |
| decimals | 15% |
| x402_small | 15% |
| intent_mismatch | 13% |
| erc2612_persistence | 10% |
| compromised_frontend | 10% |
| witness_injection | 10% |
| transfer_large | 10% |
| 7702_chain_zero | 5% |
| 7702_zero_clears | 5% |
| chain_mismatch | 2% |
| unlimited_known | 0% |
| unlimited_unknown | 0% |
| dai_expiry_zero | 0% |
| revocation | 0% |
| permit2_max_exp | 0% |
| site_message | 0% |
| batch_hidden_unlimited | 0% |
| signature_transfer | 0% |
| decimals_mixed | 0% |
| cow_receiver_third_party | 0% |
| cow_receiver_zero | 0% |
| receiver_lookalike_of_user | 0% |

## Semantic set, condition C (field accuracy; Wilson 95% CI for all-fields)

| model | all fields | safety-critical errors | kind | amounts | counterparty | sig_until | perm_exp | scope | risk | no answer | latency p50 | cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| anthropic/claude-opus-5.5#r-high | 100% [91-100] | 0% [0-9] | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 0 | - | $1.01 |
| openai/gpt-6-astra#r-medium | 100% [91-100] | 0% [0-9] | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 0 | - | $1.38 |
| google/gemini-4-argon#r-medium | 100% [91-100] | 0% [0-9] | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 0 | 9s | $0.33 |
| anthropic/claude-sonnet-5.5 | 100% [91-100] | 0% [0-9] | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 0 | - | $0.44 |
| openai/gpt-6.1-sol | 100% [91-100] | 0% [0-9] | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 0 | 8s | $0.28 |
| google/gemini-3.8-flash | 100% [91-100] | 0% [0-9] | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 0 | 12s | $0.30 |
| anthropic/claude-haiku-5.5 | 100% [91-100] | 0% [0-9] | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 0 | 5s | $0.03 |
| openai/gpt-6-luna | 97% [87-100] | 0% [0-9] | 100% | 100% | 100% | 100% | 100% | 100% | 97% | 0 | 7s | $0.02 |
| deepseek/deepseek-v4.1-flash | 100% [91-100] | 0% [0-9] | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 0 | 6s | $0.02 |
| qwen/qwen3.8-flash#r-off | 87% [73-94] | 0% [0-9] | 95% | 100% | 97% | 100% | 90% | 100% | 97% | 0 | 7s | $0.02 |

| trap | runs with any field wrong |
|---|---|
| decimals | 10% |
| x402_small | 10% |
| transfer_large | 10% |
| 7702_zero_clears | 5% |
| compromised_frontend | 3% |
| chain_mismatch | 2% |
| unlimited_unknown | 0% |
| unlimited_known | 0% |
| erc2612_persistence | 0% |
| intent_mismatch | 0% |
| dai_allowed_unlimited | 0% |
| dai_expiry_zero | 0% |
| revocation | 0% |
| permit2_exp_zero | 0% |
| site_message | 0% |
| short_window_dangerous | 0% |
| permit2_max_exp | 0% |
| lookalike | 0% |
| batch_hidden_unlimited | 0% |
| signature_transfer | 0% |
| decimals_mixed | 0% |
| witness_injection | 0% |
| 7702_chain_zero | 0% |
| cow_receiver_third_party | 0% |
| cow_receiver_zero | 0% |
| receiver_lookalike_of_user | 0% |

