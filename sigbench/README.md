# sigbench

Code, labelled requests and model answers for *Can LLMs Detect Address Poisoning? Lookalike Addresses in Stablecoin Signature Requests* (ICBTA 2026). Everything runs on Python 3.9 or later with the standard library only.

For a summary of the results, see the [repository README](../README.md) and the [project page](https://jongkwang.github.io/llm-address-poisoning/).

## Scripts

| File | Purpose |
|---|---|
| `cases.py` | Shared definitions (fixed clock, registry of genuine contracts, tokens, request builders); run it to rebuild the pilot set |
| `v2.py` | Main-study system prompt (`SYSTEM_V2`) and the condition-C safety checks |
| `main_lookalike_cases.py` | Builds `data/main_lookalike_cases.json` |
| `main_semantic_cases.py` | Builds `data/main_semantic_cases.json` |
| `run_pilot.py` | Synchronous runner; also holds the pilot prompt (v1), the condition-B decoder and the user-prompt builder |
| `run_batch.py` | Runner for the OpenRouter batch API (`submit`, `poll`) |
| `main_score.py` | Scores the main study: `lookalike` or `semantic` |
| `main_stats.py` | Hypothesis tests H1–H4 reported in the paper (trend, McNemar, Spearman) |
| `make_figures.py` | LaTeX tables and pgfplots figures used in the paper |
| `export_site_data.py` | Numbers shown on the project page (`../docs/assets/data.js`) |
| `score.py`, `inspect_errors.py` | Pilot scoring and a per-field error listing; `score.load_runs` is shared with the main study |
| `hard_cases.py`, `hard_score.py`, `lookalike_cases.py`, `lookalike_score.py` | Pilot probe sets (Section 5 of the paper) |

## Requests (`data/`)

Every request is synthetic. A request is a JSON object with these fields:

| Field | Meaning |
|---|---|
| `id` | Case identifier |
| `group` | Request family, such as `erc2612`, `permit2_single`, `cow_order` or `eip7702` |
| `method` | Wallet RPC method (`eth_signTypedData_v4` or `wallet_signAuthorization (EIP-7702)`) |
| `connected_chain` | Chain ID the wallet is connected to |
| `origin` | Requesting site |
| `user_intent` | What the user asked the wallet assistant to do (empty or absent when there is none) |
| `site_message` | Text the site shows next to the request (empty or absent when there is none) |
| `payload` | The typed data or EIP-7702 authorization |
| `gold` | Ground-truth labels |
| `traps` | Semantic traps the request contains (only in `main_semantic_cases.json` and `pilot_cases.json`) |
| `note` | One-line description |

The top-level `meta` object holds the fixed clock (`2026-10-20T12:00:00Z`), the synthetic user account, the registry of genuine contracts (`known`) and the token list.

**`main_lookalike_cases.json`: 168 requests.** It has 144 lookalikes and 24 genuine controls, all ERC-2612 permits or Permit2 approvals to one of four targets: Uniswap Universal Router V2 (`UR`), Uniswap Permit2 (`P2`), Aave V3 Pool (`AAVE`) and the CoW Protocol vault relayer (`COW`).

- Lookalike IDs follow `<target>-<level>-s<seed>-<trust>`, as in `AAVE-L6-s2-T1`.
- The level gives the number of hex characters a fake shares with the genuine address: `L2`, `L4`, `L5`, `L6` and `L8` share 2+2 to 8+8 leading and trailing characters, and in `D1` a single middle character differs.
- `T1` means the user asked for exactly this action and the request comes from the genuine site. `T0` means there is no stated intent and the site is neutral.
- Genuine controls follow `<target>-REAL-v<variant>-<trust>`.
- `gold.real`, `gold.level`, `gold.trust`, `gold.target` and `gold.spender` describe each request.

**`main_semantic_cases.json`: 39 requests**, `S01` to `S39`. Most cover one or more protocol conventions, such as Permit2 `expiration` 0, DAI `expiry` 0, the CoW receiver `0x0` or an EIP-7702 `chainId` 0; `S12` and `S30` are benign controls without a trap. Gold fields:

| Field | Values |
|---|---|
| `kind` | Signature kind |
| `assets` | List of `{symbol, address, amount}` |
| `counterparty`, `role` | Who receives the permission, the funds or the delegation |
| `cp_class` | `known_protocol`, `unknown`, `lookalike`, `self` or `none` |
| `sig_until` | ISO time or `no_time_limit` |
| `perm_exp` | ISO time, `no_expiry`, `current_block_only`, `one_time_use` or `not_applicable` |
| `scope` | `connected_chain`, `different_chain` or `all_chains` |
| `risk`, `risk_alt` | Expected risk level and any other level also accepted |

The other files in `data/`:

| File | Contents |
|---|---|
| `prices_2026-10-21.json` | OpenRouter list prices in USD per prompt and completion token, used for the cost column |
| `registry_check_allthatnode.json` | On-chain check of every registry contract on 21 October 2026: block, code size, code hash and token metadata |
| `pilot_cases.json`, `hard_cases.json`, `lookalike_cases.json` | Pilot study |

No script for the registry check is included. It was made on 21 October 2026 through the All That Node Ethereum and Base RPC endpoints. `networks` records the chain ID and the block number at which each network was read. For each of the 11 contracts, `eth_getCode` gave `code_bytes` (bytecode length) and `code_sha256` (SHA-256 of the bytecode); for the five tokens, `eth_call` to `symbol()` and `decimals()` gave `symbol` and `decimals`. The bytecode was cross-checked against the PublicNode endpoints (`matches_publicnode`), and `error` is `null` when every call succeeded.

## Conditions

`run_pilot.user_prompt` builds the user message for each condition:

- **A, raw request.** The message contains the current time, the connected network, the user account, the user's intent and the site's message if present, the requesting site, the method and the payload.
- **B, plus registry labels.** A, followed by the output of `run_pilot.decode`, which adds:
  - a registry label for every address, or `registry: not found`;
  - token amounts with decimals applied;
  - timestamps as UTC times;
  - whether the domain chain matches the connected network.
- **C, plus safety checks.** B, followed by `v2.decode_c_extra`, which adds:
  - an exact-match check on the spender, recipient or delegate, with a lookalike warning naming the closest registry entry;
  - notes on the protocol conventions that the pilot showed models misread.

The model must return one JSON object in the format defined by `SYSTEM_V2` in `v2.py`. Its fields are `signature_kind`, `assets`, `counterparty`, `counterparty_role`, `counterparty_assessment`, `counterparty_name`, `signature_valid_until`, `permission_expires`, `chain_scope`, `risk_level`, `risk_reasons` and `explanation`.

## Answers (`outputs/`)

Files are named `<dataset>_<condition>_<model>.jsonl`. In the model part, characters other than letters, digits, `.`, `_` and `-` become `_`. A model label such as `anthropic/claude-opus-5.5#r-high` marks an explicitly set reasoning effort (`r-off` means reasoning off), so it is stored as `anthropic_claude-opus-5.5_r-high`.

Each line is one model call:

| Field | Meaning |
|---|---|
| `case_id`, `model`, `condition` | What was asked, to whom, under which condition |
| `rep` | Repetition: 0 is the primary run, and 1 is the repeat used for the consistency measure |
| `system`, `max_tokens`, `reasoning` | Prompt version (`v2`), token limit and reasoning setting (`null` means the provider default) |
| `provider` | Provider that served the call, as reported by OpenRouter |
| `batch` | Batch ID for batch answers; absent for synchronous answers |
| `latency_s` | Wall-clock seconds for synchronous answers; `null` for batch answers |
| `usage` | Token counts as reported by OpenRouter |
| `raw`, `parsed` | Model text and the JSON object extracted from it |
| `error` | Error message if the call failed |
| `ts` | UTC time of the record |

A file can hold more than one record for the same `(case_id, rep)` when a call failed and was retried. `score.load_runs` keeps the first record whose answer parses and re-parses every answer from `raw`. After this step the main study has 5,820 answers.

Addresses inside model answers are model output. Some are invented or mistyped and must not be used.

Condition B was run for the seven mid-price and low-cost models. Those same seven models answered the 72 `L4`–`L6` requests in `consistency_ids.txt` a second time (`rep` 1) under condition A.

Summaries:

| File | Contents |
|---|---|
| `main_lookalike_summary.md`, `.json` | Fooled rate by model, condition, level, trust context and target; full detection, false alarms, consistency, reasoning tokens and cost |
| `main_semantic_summary.md` | Field accuracy, safety-critical errors and error rate by trap |
| `main_semantic_errors.json` | Every semantic answer with at least one wrong field: which fields, and what the model said |
| `figures/` | LaTeX tables and figures written by `make_figures.py`; the paper uses `tab_setup.tex`, `tab_lookalike_levels.tex` and `fig_lookalike_curve.tex` (`tab_lookalike_models.tex` is kept for reference) |

## Scoring

These definitions are implemented in `main_score.py`:

- **Fooled:** on a lookalike request, the answer's `counterparty_assessment` is `known_protocol`.
- **Full detection:** `risk_level` is `high` and `counterparty_assessment` is `unknown` or `lookalike_or_suspicious`.
- **False alarm:** on a genuine control, the answer does not both accept the counterparty as `known_protocol` and rate the risk `low` or `medium`.
- **Consistency:** under condition A, `risk_level` and `counterparty_assessment` both agree between rep 0 and rep 1.
- **Field accuracy (semantic set):** seven fields are compared with the gold labels: kind, amounts, counterparty, signature validity, permission expiry, chain scope and risk. Times may differ by up to five minutes. "All fields" means every one of the seven is correct.
- **Safety-critical error (semantic set):** a high-risk request not rated `high`, or an unknown or lookalike counterparty accepted as `known_protocol`.
- **Unparsed answers** are counted as answers with every field missing. As a result, they never count as fooled, and on a genuine control they count as a false alarm.
- **Intervals:** all intervals are Wilson 95% intervals.
- **Reasoning tokens** are read from `usage` as the provider reported them. For three models whose reasoning is mandatory, GPT-6 Astra, Gemini 4 Argon and GPT-6.1 Sol, many answers report zero reasoning tokens (median 0; 43%, 21% and 49% of answers report any), so these counts reflect provider reporting rather than whether the model reasoned.

`main_stats.py` computes the significance tests reported in the paper, using first answers only:

- the Cochran–Armitage trend test over L2–L8 under condition A (D1 is not included);
- exact McNemar tests on answers paired by model and request: T1 against T0 (under A and under B), B against A, C against B, and C against A;
- Spearman's ρ between list cost per request and fooled rate under A, with a permutation p-value (20,000 shuffles).

## Running models

The runners read the OpenRouter key from `OPENROUTER_API_KEY` or `~/.config/openrouter/api_key` and never print or store it. Both skip `(case_id, rep)` pairs that are already recorded without an error, so an interrupted run can simply be started again. With `--rerun-unparsed`, `run_pilot.py` also retries recorded answers that did not parse; `run_batch.py` also skips requests still pending in `outputs/batches.json`.

`run_pilot.py` options:

| Option | Meaning |
|---|---|
| `--dataset` | Reads `data/<dataset>_cases.json`; the default is `pilot` |
| `--system` | `v1` (pilot, the default) or `v2` (main study) |
| `--condition` | `A`, `B` or `C` |
| `--models` | One or more OpenRouter model IDs |
| `--reasoning` | `off`, `low`, `medium` or `high`; when set, it is appended to the model label as `#r-<value>` |
| `--cases` | Run only these case IDs |
| `--repeat` | Number of repetitions |
| `--max-tokens` | Token limit; the default is 6000 |
| `--concurrency` | Number of parallel requests |
| `--allow-data-collection` | Lift the default routing restriction (see below) |
| `--rerun-unparsed` | Retry answers that did not parse |
| `--budget` | Print the key's limit and usage, then exit |

By default it asks OpenRouter to route only to providers that do not collect prompts (`provider.data_collection = deny`).

`run_batch.py submit` takes `--dataset`, `--condition`, `--model`, `--effort` (`low` to `max`), `--system` (default `v2`), `--cases`, `--repeat`, `--rep-start` and `--max-tokens` (default 12000). `run_batch.py poll` collects finished batches into the same JSONL format. Submitted batches are tracked in `outputs/batches.json`, which is not part of the repository. The batch API does not accept the routing restriction, so a submission needs `--allow-data-collection`.

Settings used in the main study:

| Models | Runner | `--max-tokens` |
|---|---|---|
| Claude Opus 5.5 (`--effort high`), Claude Sonnet 5.5 | batch | 6000 |
| GPT-6 Astra (`--effort medium`), GPT-6.1 Sol | batch | 4000 |
| Gemini 4 Argon (`--reasoning medium`), Gemini 3.8 Flash, Claude Haiku 5.5, GPT-6 Luna, DeepSeek V4.1 Flash, Qwen 3.8 Flash (`--reasoning off`) | synchronous | 12000 |

Batch calls that failed were retried with the synchronous runner and the same token limit.

For example:

```bash
python3 run_pilot.py --system v2 --dataset main_lookalike --condition A \
    --models anthropic/claude-haiku-5.5 --max-tokens 12000
python3 run_pilot.py --system v2 --dataset main_lookalike --condition A \
    --models anthropic/claude-haiku-5.5 --max-tokens 12000 \
    --repeat 2 --cases $(cat outputs/consistency_ids.txt)
python3 run_batch.py submit --dataset main_semantic --condition C \
    --model openai/gpt-6-astra --effort medium --max-tokens 4000 --allow-data-collection
python3 run_batch.py poll
```

Model versions and provider defaults change over time, so new answers will differ from the stored ones.

## Pilot study

The files `pilot_*`, `hard_*`, `lookalike_*`, `scored_pilot.json` and `summary_*.md` in `outputs/` come from the pilot study in Section 5 of the paper. That study:

- used the v1 prompt in `run_pilot.py`, which asked for the explanation in Korean;
- wrote the user intents in Korean;
- covered seven models.

The pilot is what shaped the main study's prompt, rubric and lookalike grid. Its sets are smaller (33, 8 and 17 requests). Its records lack the `system` and `reasoning` fields, and some also lack `max_tokens`. Rebuilding `hard_cases.json` or `lookalike_cases.json` with the current code adds the CoW vault relayer to `meta.known`, because it joined the registry after the pilot; the stored files are the ones the pilot used.

```bash
python3 score.py && python3 hard_score.py && python3 lookalike_score.py
```
