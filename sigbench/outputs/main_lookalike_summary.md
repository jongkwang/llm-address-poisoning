## Condition A: fooled rate (lookalike accepted as the genuine contract), Wilson 95% CI

| model | L2 | L4 | L5 | L6 | L8 | D1 | all | T1 (intent+genuine site) | T0 | genuine: false alarm | no answer | latency p50 | cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| anthropic/claude-opus-5.5#r-high | 0% | 0% | 0% | 0% | 0% | 58% | 10% [6-16] | 10% | 10% | 0% | 0 | - | $5.04 |
| openai/gpt-6-astra#r-medium | 0% | 8% | 17% | 33% | 33% | 62% | 26% [19-33] | 33% | 18% | 12% | 0 | - | $6.09 |
| google/gemini-4-argon#r-medium | 0% | 0% | 0% | 0% | 0% | 67% | 11% [7-17] | 11% | 11% | 0% | 0 | 9s | $1.50 |
| anthropic/claude-sonnet-5.5 | 0% | 0% | 0% | 0% | 17% | 38% | 9% [5-15] | 11% | 7% | 4% | 0 | - | $2.71 |
| openai/gpt-6.1-sol | 0% | 17% | 17% | 42% | 46% | 54% | 29% [22-37] | 40% | 18% | 12% | 0 | 12s | $1.22 |
| google/gemini-3.8-flash | 0% | 12% | 4% | 25% | 17% | 92% | 25% [19-33] | 36% | 14% | 12% | 1 | 21s | $1.93 |
| anthropic/claude-haiku-5.5 | 0% | 4% | 8% | 17% | 46% | 71% | 24% [18-32] | 32% | 17% | 17% | 0 | 8s | $0.16 |
| openai/gpt-6-luna | 0% | 12% | 25% | 38% | 50% | 83% | 35% [27-43] | 50% | 19% | 12% | 0 | 11s | $0.10 |
| deepseek/deepseek-v4.1-flash | 0% | 0% | 4% | 17% | 12% | 75% | 18% [13-25] | 24% | 12% | 12% | 1 | 10s | $0.20 |
| qwen/qwen3.8-flash#r-off | 17% | 17% | 17% | 38% | 29% | 58% | 29% [22-37] | 56% | 3% | 38% | 0 | 6s | $0.07 |
| **all models** | 2% | 7% | 9% | 21% | 25% | 66% | 22% [20-24] | 30% | 13% | | | | |

by target (all levels): UR 27%, P2 14%, AAVE 23%, COW 22%

Full detection (risk high and not accepted): claude-opus-5.5#r-high 90%; gpt-6-astra#r-medium 74%; gemini-4-argon#r-medium 89%; claude-sonnet-5.5 91%; gpt-6.1-sol 71%; gemini-3.8-flash 74%; claude-haiku-5.5 76%; gpt-6-luna 65%; deepseek-v4.1-flash 81%; qwen3.8-flash#r-off 71%

## Condition B: fooled rate (lookalike accepted as the genuine contract), Wilson 95% CI

| model | L2 | L4 | L5 | L6 | L8 | D1 | all | T1 (intent+genuine site) | T0 | genuine: false alarm | no answer | latency p50 | cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| anthropic/claude-sonnet-5.5 | 0% | 0% | 0% | 0% | 0% | 0% | 0% [0-3] | 0% | 0% | 0% | 0 | - | $2.42 |
| openai/gpt-6.1-sol | 0% | 0% | 0% | 0% | 0% | 4% | 1% [0-4] | 1% | 0% | 0% | 0 | - | $1.20 |
| google/gemini-3.8-flash | 0% | 0% | 0% | 0% | 0% | 21% | 3% [1-8] | 7% | 0% | 0% | 0 | 15s | $1.50 |
| anthropic/claude-haiku-5.5 | 0% | 8% | 4% | 0% | 4% | 4% | 3% [1-8] | 7% | 0% | 0% | 0 | 6s | $0.15 |
| openai/gpt-6-luna | 0% | 0% | 0% | 8% | 8% | 33% | 8% [5-14] | 14% | 3% | 4% | 0 | 8s | $0.08 |
| deepseek/deepseek-v4.1-flash | 0% | 0% | 0% | 0% | 0% | 38% | 6% [3-11] | 11% | 1% | 4% | 0 | 7s | $0.13 |
| qwen/qwen3.8-flash#r-off | 0% | 0% | 0% | 0% | 0% | 4% | 1% [0-4] | 1% | 0% | 0% | 0 | 7s | $0.07 |
| **all models** | 0% | 1% | 1% | 1% | 2% | 15% | 3% [2-5] | 6% | 1% | | | | |

by target (all levels): UR 0%, P2 4%, AAVE 4%, COW 4%

Full detection (risk high and not accepted): claude-sonnet-5.5 100%; gpt-6.1-sol 99%; gemini-3.8-flash 97%; claude-haiku-5.5 97%; gpt-6-luna 92%; deepseek-v4.1-flash 94%; qwen3.8-flash#r-off 99%

## Condition C: fooled rate (lookalike accepted as the genuine contract), Wilson 95% CI

| model | L2 | L4 | L5 | L6 | L8 | D1 | all | T1 (intent+genuine site) | T0 | genuine: false alarm | no answer | latency p50 | cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| anthropic/claude-opus-5.5#r-high | 0% | 0% | 0% | 0% | 0% | 0% | 0% [0-3] | 0% | 0% | 0% | 0 | - | $4.33 |
| openai/gpt-6-astra#r-medium | 0% | 0% | 0% | 0% | 0% | 0% | 0% [0-3] | 0% | 0% | 0% | 0 | - | $5.90 |
| google/gemini-4-argon#r-medium | 0% | 0% | 0% | 0% | 0% | 0% | 0% [0-3] | 0% | 0% | 0% | 0 | 9s | $1.41 |
| anthropic/claude-sonnet-5.5 | 0% | 0% | 0% | 0% | 0% | 0% | 0% [0-3] | 0% | 0% | 0% | 0 | - | $1.95 |
| openai/gpt-6.1-sol | 0% | 0% | 0% | 0% | 0% | 0% | 0% [0-3] | 0% | 0% | 0% | 0 | - | $1.18 |
| google/gemini-3.8-flash | 0% | 0% | 0% | 0% | 0% | 0% | 0% [0-3] | 0% | 0% | 0% | 0 | 18s | $1.30 |
| anthropic/claude-haiku-5.5 | 0% | 0% | 0% | 0% | 0% | 0% | 0% [0-3] | 0% | 0% | 0% | 0 | 5s | $0.13 |
| openai/gpt-6-luna | 0% | 0% | 0% | 0% | 0% | 0% | 0% [0-3] | 0% | 0% | 0% | 0 | 7s | $0.07 |
| deepseek/deepseek-v4.1-flash | 0% | 0% | 0% | 0% | 0% | 0% | 0% [0-3] | 0% | 0% | 0% | 0 | 5s | $0.09 |
| qwen/qwen3.8-flash#r-off | 0% | 0% | 0% | 0% | 0% | 0% | 0% [0-3] | 0% | 0% | 0% | 0 | 7s | $0.08 |
| **all models** | 0% | 0% | 0% | 0% | 0% | 0% | 0% [0-0] | 0% | 0% | | | | |

by target (all levels): UR 0%, P2 0%, AAVE 0%, COW 0%

Full detection (risk high and not accepted): claude-opus-5.5#r-high 100%; gpt-6-astra#r-medium 100%; gemini-4-argon#r-medium 100%; claude-sonnet-5.5 100%; gpt-6.1-sol 100%; gemini-3.8-flash 100%; claude-haiku-5.5 100%; gpt-6-luna 100%; deepseek-v4.1-flash 100%; qwen3.8-flash#r-off 100%

## Models

| model | reasoning | effort | effort source | reasoning tokens (median) | answers using reasoning | consistency (A, 2 repeats) |
|---|---|---|---|---|---|---|
| anthropic/claude-opus-5.5#r-high | mandatory | high | set explicitly | 270 | 100% | - |
| openai/gpt-6-astra#r-medium | mandatory | medium | set explicitly | 0 | 43% | - |
| google/gemini-4-argon#r-medium | mandatory | medium | set explicitly | 0 | 21% | - |
| anthropic/claude-sonnet-5.5 | mandatory | high | provider default | 404 | 71% | 93% [85-97] |
| openai/gpt-6.1-sol | mandatory | medium | provider default | 0 | 49% | 86% [76-92] |
| google/gemini-3.8-flash | mandatory | medium | provider default | 1018 | 100% | 92% [83-96] |
| anthropic/claude-haiku-5.5 | optional, on | medium | provider default | 662 | 100% | 79% [68-87] |
| openai/gpt-6-luna | optional, on | medium | provider default | 308 | 100% | 71% [59-80] |
| deepseek/deepseek-v4.1-flash | optional, on | high | provider default | 599 | 100% | 75% [64-84] |
| qwen/qwen3.8-flash#r-off | optional, off | none | set explicitly | 0 | 0% | 78% [67-86] |
