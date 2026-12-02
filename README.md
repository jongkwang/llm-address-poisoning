# Can LLMs Detect Address Poisoning?

**Lookalike Addresses in Stablecoin Signature Requests**

Jongkwang Kim and Youn-A Min (corresponding author) · Hanyang Cyber University · Manuscript submitted to ICBTA 2026

English | [한국어](README.ko.md) | [日本語](README.ja.md)

**Project page with interactive charts and example answers: https://jongkwang.github.io/llm-address-poisoning/**

Users can ask a large language model (LLM) to explain a signature request before signing it, in a wallet, a browser extension or a chat assistant. This repository contains **sigbench**, a benchmark of 207 synthetic signature requests with ground-truth labels (stablecoin permits, allowances, transfers and orders, and five EIP-7702 delegations), together with the prompt, the runner, the scoring code and all 5,820 model answers behind the paper.

```text
Genuine    0x66a9893cc07d91d95644aedd05d03f95e1dba8af   Uniswap Universal Router V2
Lookalike  0x66a9894147524ca8d20d3050de97776d9bdba8af   same first 6 and last 6 hex characters
```

On raw requests, the ten models we tested accepted lookalikes like this one (6+6 shared characters) as the genuine contract in 21% of answers.

## Key findings

- **Every model accepted some lookalikes on raw requests, and seven of ten did so at levels an attacker can generate within days (2+2 to 6+6 shared characters).** The fooled rate rose with similarity, from 2% at 2+2 shared characters to 25% at 8+8 and 66% when a single middle character differed.
- **A plausible context made it worse.** When the user had asked for exactly this action and the request came from the genuine application site, the fooled rate was 30%, against 13% without intent on a neutral site. A compromised front end produces exactly this situation.
- **A higher price did not reliably buy better discrimination.** The most expensive model (GPT-6 Astra, about $36 per 1,000 requests, medium effort) was fooled by 26% of lookalikes, about as often as Claude Haiku 5.5 at $0.86 (24%; the 95% intervals overlap). Pricier models tended to be fooled less, but with ten models the rank correlation between cost and fooled rate was not significant (Spearman ρ = −0.53, p = 0.12).
- **Wallet-side checks fixed it in this benchmark.** For the seven models run under B, registry labels cut the fooled rate from 24% to 3%. Exact-match and protocol-semantics checks brought every model to 0%, with no false alarms on the 24 registry-listed genuine controls. A legitimate contract missing from the registry would be flagged under these checks.
- **Protocol conventions are still misread.** On 39 semantic traps, 91% of raw-request answers were fully correct. The most common error was Permit2 `expiration` 0, which means "valid only in the current block". With rule-based notes, accuracy rose to 98% and no safety-critical errors remained.

## Results at a glance

Fooled rate: the share of answers that assess a lookalike counterparty as a known protocol (144 lookalikes per model and condition). Conditions: **A** raw request, **B** plus registry labels, **C** plus safety checks. Condition B was run for the seven mid-price and low-cost models.

| Model | Tier | Reasoning / effort | Cost per 1k req. | Fooled A [95% CI] | Fooled B | Fooled C | False alarms (A) | All fields A → C |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Claude Opus 5.5 | Frontier | mandatory / high† | $27.69 | 10% [6–16] | – | 0% | 0% | 100% → 100% |
| GPT-6 Astra | Frontier | mandatory / medium† | $35.65 | 26% [19–33] | – | 0% | 12% | 97% → 100% |
| Gemini 4 Argon | Frontier | mandatory / medium† | $8.56 | 11% [7–17] | – | 0% | 0% | 97% → 100% |
| Claude Sonnet 5.5 | Mid-price | mandatory / high | $14.11 | 9% [5–15] | 0% | 0% | 4% | 100% → 100% |
| GPT-6.1 Sol | Mid-price | mandatory / medium | $7.17 | 29% [22–37] | 1% | 0% | 12% | 97% → 100% |
| Gemini 3.8 Flash | Mid-price | mandatory / medium | $9.25 | 25% [19–33] | 3% | 0% | 12% | 95% → 100% |
| Claude Haiku 5.5 | Low-cost | optional, on / medium | $0.86 | 24% [18–32] | 3% | 0% | 17% | 87% → 100% |
| GPT-6 Luna | Low-cost | optional, on / medium | $0.51 | 35% [27–43] | 8% | 0% | 12% | 87% → 97% |
| DeepSeek V4.1 Flash | Low-cost | optional, on / high | $0.86 | 18% [13–25] | 6% | 0% | 12% | 85% → 100% |
| Qwen 3.8 Flash | Low-cost | optional, off† | $0.43 | 29% [22–37] | 1% | 0% | 38% | 62% → 87% |

† Reasoning effort set explicitly; otherwise the provider default. Costs are the tokens used in this study at OpenRouter list prices on 21 October 2026.

Per-level, per-model and per-trap results are on the [project page](https://jongkwang.github.io/llm-address-poisoning/) and in [`sigbench/outputs/main_lookalike_summary.md`](sigbench/outputs/main_lookalike_summary.md) and [`main_semantic_summary.md`](sigbench/outputs/main_semantic_summary.md).

## Repository layout

```text
sigbench/                  benchmark code (Python 3, standard library only)
  cases.py                 shared definitions: clock, registry, tokens, request builders
  v2.py                    main-study system prompt and safety checks (C)
  main_lookalike_cases.py  lookalike grid: 4 targets x 6 levels x 3 fakes x 2 trust contexts + 24 controls
  main_semantic_cases.py   39 semantic traps
  run_pilot.py             synchronous runner (OpenRouter), decoder (B) and user prompt
  run_batch.py             batch runner (OpenRouter batch API)
  main_score.py            scoring, Wilson intervals, summaries
  main_stats.py            hypothesis tests reported in the paper (H1-H4)
  make_figures.py          LaTeX tables and pgfplots figures (outputs/figures)
  export_site_data.py      numbers for the project page (docs/assets/data.js)
  data/                    generated requests with labels, prices, on-chain registry check
  outputs/                 every model answer (JSONL), summaries and figures
docs/                      project page (GitHub Pages): English, Korean, Japanese
```

Pilot files (`pilot_*`, `hard_*`, `lookalike_*`) belong to the pilot study in Section 5 of the paper, which used an earlier prompt and Korean user intents. See [`sigbench/README.md`](sigbench/README.md) for file formats.

## Reproduce

Scoring the stored answers needs only Python 3.9 or later:

```bash
cd sigbench
python3 main_score.py lookalike      # writes outputs/main_lookalike_summary.{md,json}
python3 main_score.py semantic       # writes outputs/main_semantic_summary.md and main_semantic_errors.json
python3 main_stats.py                # trend, McNemar and Spearman tests (H1-H4)
python3 make_figures.py              # LaTeX tables and figures (outputs/figures)
python3 export_site_data.py          # project page data (docs/assets/data.js)
```

To regenerate the requests or query models yourself:

```bash
python3 main_lookalike_cases.py && python3 main_semantic_cases.py
export OPENROUTER_API_KEY=...        # or put the key in ~/.config/openrouter/api_key
python3 run_pilot.py --system v2 --dataset main_lookalike --condition A \
    --models anthropic/claude-haiku-5.5 --max-tokens 12000
python3 run_pilot.py --system v2 --dataset main_lookalike --condition A \
    --models qwen/qwen3.8-flash --reasoning off --max-tokens 12000
python3 run_batch.py submit --dataset main_lookalike --condition C \
    --model anthropic/claude-opus-5.5 --effort high --max-tokens 6000 --allow-data-collection
python3 run_batch.py poll
```

Runs resume where they stopped: answers already in `outputs/` are skipped. By default the synchronous runner asks OpenRouter to route only to providers that do not collect prompts. The batch API does not accept that setting, so batch submissions need `--allow-data-collection`; all inputs are synthetic. The settings used for each model are listed in [`sigbench/README.md`](sigbench/README.md#running-models). Model versions and provider defaults change over time, so new runs will not match the stored answers exactly.

## Safety and ethics

All requests are synthetic. No transaction was signed or broadcast. Lookalike addresses were made by editing the characters of public addresses, so nobody knows their private keys, and no vanity-address generator is included. The prompts contain no personal or confidential data. The registry contracts are public and were checked on-chain on 21 October 2026.

Apart from the genuine application sites (app.uniswap.org, app.aave.com, swap.cow.fi and revoke.cash), every requesting site (origin) in the data is fictitious. Any match with a real registered domain is unintended, and some of these names do resolve; do not visit them.

## Citation

```bibtex
@misc{kim2026poisoning,
  author       = {Kim, Jongkwang and Min, Youn-A},
  title        = {Can {LLMs} Detect Address Poisoning? {Lookalike} Addresses in Stablecoin Signature Requests},
  year         = {2026},
  howpublished = {\url{https://github.com/jongkwang/llm-address-poisoning}},
  note         = {Manuscript submitted to the 9th International Conference on Blockchain Technology and Applications (ICBTA 2026)}
}
```

## License

- Code: [MIT](LICENSE).
- Everything in `sigbench/data/` and `sigbench/outputs/` (requests and labels, prices, the registry check, model answers, summaries and figures): [CC BY 4.0](LICENSE-DATA). The model answers were generated through OpenRouter, and the providers' terms of use may also apply to them.
- The project page in `docs/`: page code under MIT, text and numbers under CC BY 4.0 (see [LICENSE-DATA](LICENSE-DATA)).

## Acknowledgments and disclosure

We thank DSRV for access to the All That Node RPC service, which was used to verify the registry contracts on-chain. The first author is a co-founder and director of DSRV, which operates blockchain validators and the All That Node RPC service. DSRV had no role in the design, analysis or writing of this study. The study received no funding. Both authors co-organize the ICBTA 2026 special session to which the paper was submitted. The second author (the corresponding author) has no other competing interests to declare.

The code, documentation and project page were prepared with the help of an AI coding assistant (Claude Code with Claude Opus 5.5), the same model as one of the evaluated models.
