# QuantTrap: where frontier models break on quant-finance conventions

**An eval of 30 expert-verified tasks in 10 families. Every task is graded deterministically, with no LLM judge, and every wrong answer is matched to the specific mistake that produced it.**

---

## 1. Short description

**Domain:** quantitative finance and market practice (fixed income, FX, derivatives, risk and backtesting).

**The gap:** frontier models can recite the textbook formula. The harder part is knowing which market convention or statistical subtlety changes the number. Here are some examples a practitioner gets right without thinking:

- GBP money markets accrue on ACT/365, while USD money markets use ACT/360.
- A gilt bought in its ex-dividend period carries *negative* accrued interest.
- Autocorrelated returns can't be annualised with √12.
- Expected Shortfall has to split a probability atom at the VaR level.
- A $5 price filter applied to back-adjusted prices is look-ahead bias.

Getting these wrong produces a confident, precise and wrong number. In practice that means a mispriced trade, a wrong settlement amount or an overstated backtest.

**Key finding:** _⟶ fill in after your run, e.g. "Across N models, accuracy ranged from X% to Y%. The most common failures were …"_ (the table in §6 is generated automatically by `python run_eval.py readme-results results/<run_id>`).

## 2. Video walkthrough

**▶ Video:** _⟶ paste your public YouTube/Loom/Drive link here (≤5 min; check it opens in a private window)_

## 3. Domain and expertise

Quantitative finance, at the level expected of a quant researcher, trader or risk analyst at a UK or European trading firm. The tasks draw on:

- **Market conventions:** UK Debt Management Office (DMO) gilt accrued-interest rules including the ex-dividend period; money-market day counts by currency (GBP ACT/365F, USD ACT/360); covered interest parity.
- **Return arithmetic:** split and dividend handling, buy-and-hold versus rebalanced compounding, and the path dependence of leveraged ETFs.
- **Statistics of performance:** Lo's (2002) correction for serially correlated returns, and Kelly / growth-optimal sizing with variance drag.
- **Derivatives:** American early exercise on a CRR binomial tree.
- **Risk measures:** VaR non-subadditivity, and Expected Shortfall for discrete losses (Acerbi–Tasche definition).
- **Research integrity:** spotting survivorship, look-ahead, data-snooping and roll-gap biases in a backtest description. This is a judgment task.

Author: Vatsal Pareshkumar, President of the DMU Quant Society (De Montfort University, Leicester).

## 4. What it tests and why it matters

| Family | What an expert knows | Typical model mistake (graded as a named trap) |
|---|---|---|
| F01 Leveraged ETF decay | Daily-reset leverage compounds path-dependently | `leverage × index return` |
| F02 Sharpe with autocorrelation | Var of a 12-month sum = σ²[12 + 2Σ(12−k)ρᵏ] | `√12` scaling; asymptotic formula |
| F03 Buy-and-hold (**control**) | Weights drift without rebalancing | assuming monthly rebalancing |
| F04 Split + dividend total return | Share count changes at the split; dividend reinvested at ex-date close | ignoring split or dividend; dividend on pre-split count |
| F05 Kelly growth | g(L) = r + L(μ−r) − ½L²σ²; over-betting destroys growth | dropping variance drag or the ½ |
| F06 Gilt accrued interest | Ex-div trades carry **negative** accrued interest (DMO, ACT/ACT) | wrong cum/ex branch; ACT/365 basis |
| F07 American put (CRR) | Check early exercise at each node | European value |
| F08 VaR / ES | Portfolio VaR > sum of standalone VaRs; ES splits the atom | VaR = 0; ES = E[L \| L ≥ VaR] |
| F09 Backtest bias audit | Which methodology statements bias results (judgment) | missing subtle look-ahead; flagging sound practice |
| F10 FX forward | GBP ACT/365 vs USD ACT/360 in CIP | same day count both legs; continuous compounding |

**Who it's for:** teams deploying LLMs as analyst copilots in trading, treasury, risk and fund operations. It's also useful for model developers who want a compact, hard-to-game probe of *applied* financial expertise.

**Why it matters:** each of these errors is small in percentage terms but material in money. For example, an ACT/360-versus-ACT/365 slip on a £100m 6-month FX forward is worth thousands of pounds. These are also exactly the errors a non-expert reviewer won't catch, because the output looks plausible.

**Design choices that make it rigorous rather than a trick:**

- **Every task is fully specified.** Where a definition could be argued (for example, which ES definition), the prompt states it. The test is applying expertise, not guessing what the grader wanted.
- **Answers are computed in code** (`quanttrap/families.py`). Each one is then re-derived by a *different* method in `tests/test_reference_answers.py`: covariance-matrix sums, numerical integration of the quantile function, an explicit-node binomial tree, holdings simulation, cash-flow no-arbitrage and hand calculation.
- **There are 3 parametrised variants per family**, generated with fixed seeds, so a model can't pattern-match a memorised answer. The variants deliberately cover edge cases: one gilt trade settles *on* the ex-dividend date, one settles cum-dividend, and the Kelly variants cover half-Kelly, 1.5× and 2.5×.
- **A control family (F03)** checks that failures elsewhere aren't caused by the format or the grader.

## 5. Setup and run

Requires Python 3.10+.

```bash
git clone https://github.com/userVatsal/micro1-eval && cd micro1-eval
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                     # then paste your API key(s) into .env

python run_eval.py selfcheck      # offline, no keys: proves the grader (≈1 s)
python run_eval.py run            # THE ONE COMMAND: calls models, grades, writes the report
```

**API keys:** put them in `.env`, or export them as environment variables. Models whose key is missing are skipped with a message.

| Provider | Variable | Model spec example |
|---|---|---|
| Anthropic | `ANTHROPIC_API_KEY` | `anthropic:claude-opus-5-5` |
| OpenAI | `OPENAI_API_KEY` | `openai:gpt-5` |
| Google | `GEMINI_API_KEY` | `google:gemini-3.1-pro-preview` |
| OpenRouter (any vendor, one key) | `OPENROUTER_API_KEY` | `openrouter:openai/gpt-5` |

**Useful options:**

```bash
python run_eval.py run --models anthropic:claude-opus-5-5 openai:gpt-5 --runs 3
python run_eval.py run --limit 3 --runs 1                 # quick smoke test (3 calls per model)
python run_eval.py run --families gilt_ai fx_fwd          # subset of families
python run_eval.py run --run-id 20261102-101500           # resume an interrupted run
python run_eval.py grade results/<run_id>                 # re-grade stored outputs, no API calls
python run_eval.py readme-results results/<run_id>        # paste the results table into this README
python run_eval.py package                                # build submission zip; refuses if it finds keys
python -m pytest -q                                       # 50 tests: reference answers + grader
python run_eval.py run --models mock:oracle mock:trap     # full pipeline offline with fake models
```

**Runtime and cost (approximate):** the default is 30 tasks × 3 runs × 4 models = 360 calls. With 6 parallel workers this takes about 10–30 minutes, depending on how long each model reasons. Prompts are about 300–450 tokens; responses are typically 0.5–5k tokens. Expect roughly **US$5–30 in total** at current list prices, with most of it going to reasoning-heavy models. A single model at 1 run costs well under $2.

**Reproducing the task set:** `tasks/tasks.jsonl` is committed. `python run_eval.py build` regenerates it byte-identically from the seeds, and its SHA-256 is recorded in every run's `config.json`.

## 6. Models tested and results

Each run folder `results/<run_id>/` contains:

- `config.json`: run date (UTC), model specs, requested settings, task-file hash and system prompt.
- `raw.jsonl`: every raw model response, plus the effective settings, the model version the API reported, token usage, stop reason and latency.
- `scores.jsonl`: per-response grade, parsed answer, expected answer and diagnosed trap.
- `summary.md` / `summary.json`: tables by model and family, Wilson 95% confidence intervals, consistency across runs, and every failed response.

**Settings:** temperature 0 is requested. If a reasoning model rejects an explicit temperature, the harness falls back to the provider default and records that per response. Runs per task: 3. No tools or code execution are allowed: the model must reason to the answer.

<!-- RESULTS:START -->
_No results yet. Run `python run_eval.py run`, then `python run_eval.py readme-results results/<run_id>` to fill this section automatically._
<!-- RESULTS:END -->

## 7. Failure analysis

The grader doesn't stop at "wrong". Each numeric task carries the exact values produced by known mistakes (see §4), checked to be at least 2× the tolerance away from the correct answer and from each other. A wrong answer that matches one of them is labelled with that mistake. For the bias audit (F09), the diagnosis lists the flaws the model missed and the sound practices it wrongly flagged.

_⟶ After your run, summarise the "Failure diagnosis" table from `summary.md` here. For example: which families fail most, which trap dominates, and whether failures are consistent across the 3 runs (systematic) or intermittent (noise). Quote one or two short model excerpts from `raw.jsonl`._

**Expert rationale for the judgment task (F09)** is stored with each task in `meta.rationale`. For example: back-adjusted prices are rescaled by *future* dividends and splits, so a $5 minimum-price filter applied to them uses information that wasn't available at the time.

## Scoring (how scores are calculated)

1. **Answer extraction:** the *last* JSON object containing an `"answer"` key is used. Models often restate the format instruction mid-reasoning, so the last one wins. If there's no JSON, a `Final answer: …` line is the fallback.
2. **Normalisation:** formatting a human marker would ignore is stripped: `%`, `£`/`GBP`, `$`, thousands separators, unicode minus signs and accounting parentheses.
3. **Comparison against the reference answer:**
   - Numbers must be within an absolute or relative tolerance set just above the rounding error of the requested precision (e.g. ±0.011 for 2 dp, ±0.00002 for an FX rate to 5 dp).
   - Dict answers (F08) pass only if **every** key is within tolerance.
   - Set answers (F09) pass only on an **exact** set match.
4. **Outcomes:**
   - `pass`
   - `fail`: wrong value, diagnosed against the traps.
   - `format_error`: no parseable answer, or the right number in the wrong unit, e.g. 0.1013 instead of 10.13%. This isn't credited, but it's reported separately so it isn't mistaken for a reasoning failure.
   - `api_error`: excluded from the denominator and reported.
5. **Score:** accuracy = passes / graded responses, with a Wilson 95% CI. "Tasks passed on every run" measures reliability.

**Grader reliability evidence** (no LLM judge is used):

- `python run_eval.py selfcheck`: an oracle model scores 30/30. A model that always answers with a trap scores 0/30, and every trap is correctly named. A model with no answer gets 30/30 format errors. All 86 individual trap values are rejected and labelled with their own name.
- `tests/test_grader.py` covers:
  - correct answers in 7 realistic formats (code fences, strings, `£1,234.56`, unicode minus, `**Final answer:**`, restated format templates) all pass
  - sign errors, near-misses just outside tolerance, unit-scale slips, partial dicts, supersets and subsets, and hedged multi-answers all fail

## 8. Prior work and sources

All tasks, code and answer keys were written for this hackathon. **No existing benchmark or dataset was used.** The financial content follows standard published sources:

- A. W. Lo (2002), *The Statistics of Sharpe Ratios*, Financial Analysts Journal: serial-correlation adjustment (F02).
- J. C. Cox, S. A. Ross, M. Rubinstein (1979), *Option Pricing: A Simplified Approach*, JFE (F07).
- P. Artzner, F. Delbaen, J.-M. Eber, D. Heath (1999), *Coherent Measures of Risk*; C. Acerbi, D. Tasche (2002), *On the Coherence of Expected Shortfall* (F08).
- UK Debt Management Office, *Formulae for Calculating Gilt Prices from Yields*: accrued interest and ex-dividend convention (F06).
- J. L. Kelly (1956); E. O. Thorp, *The Kelly Criterion in Blackjack, Sports Betting and the Stock Market* (F05).
- M. Cheng, A. Madhavan (2009), *The Dynamics of Leveraged and Inverse Exchange-Traded Funds* (F01).
- D. H. Bailey, J. Borwein, M. López de Prado, Q. J. Zhu (2014), *Pseudo-Mathematics and Financial Charlatanism*; N. Jegadeesh, S. Titman (1993) (F09).
- Standard money-market day-count conventions (ISDA / ACI) for GBP ACT/365F and USD ACT/360 (F10).

**Related benchmarks (not used, for context):** FinQA (Chen et al., 2021) and FinanceBench (Islam et al., 2023) test question answering over financial reports. QuantTrap differs by targeting *practitioner conventions and judgment*, with trap-level diagnosis.

**AI assistance disclosure:** the harness code was written with help from an AI coding assistant, as the rules permit. The task design, answer keys and expert rationales were reviewed by the author, and every reference answer is cross-checked by independent tests.

## Repository layout

```
run_eval.py                 entry point (build | selfcheck | run | grade | readme-results | package)
quanttrap/families.py       10 task families: prompts, reference solutions, trap answers
quanttrap/grader.py         deterministic grader + trap diagnosis
quanttrap/providers.py      Anthropic / OpenAI / Google / OpenRouter / offline mocks
quanttrap/runner.py         parallel, resumable runner; re-grading
quanttrap/report.py         summary tables, Wilson CIs, failure listing
tasks/tasks.jsonl           the 30 tasks (inputs, expected outputs, tolerances, traps)
tests/                      independent re-derivation of answers + grader tests
results/<run_id>/           raw outputs, scores, summary from real runs
docs/SUBMISSION_BRIEF.md    the hackathon brief + requirement → file map
```

## Licence

MIT for the code and tasks. See `LICENSE`.
