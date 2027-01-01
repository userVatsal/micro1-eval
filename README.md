# QuantTrap

**30 finance questions where the obvious answer is wrong, built to catch AI models.**

[![QuantTrap on a computer and a phone, shown as a yellow board game](docs/images/showcase.png)](https://quanttrap.vercel.app)

**[Play QuantTrap live](https://quanttrap.vercel.app)**

AI models can recite a formula. The harder part is knowing which market rule changes the number. UK money markets count 365 days in a year and US ones count 360. Get that wrong on a £100m trade and the mistake costs thousands.

**Play it on your phone.** Every question is in plain words with three or four answers to tap. One is right. The rest are the exact numbers that real mistakes give.

Each question carries the exact wrong answers that known mistakes produce. So QuantTrap doesn't only say "wrong", it says **which mistake you made**.

## See it

![A wrong answer, with the mistake named underneath](docs/images/trap.png)

## The ten traps

| Topic | The mistake it catches |
| --- | --- |
| Leveraged ETFs | Multiplying the index return instead of compounding each day |
| Sharpe ratio | Scaling by √12 when returns depend on each other |
| Buy and hold (control) | Assuming monthly rebalancing |
| Splits and dividends | Ignoring one, or using the wrong share count |
| Kelly betting | Forgetting what volatility costs |
| UK gilts | Missing that interest turns negative near a payment date |
| American options | Ignoring early exercise |
| Value at risk | Assuming the losses of two assets simply add up |
| Backtest checks | Missing data from the future |
| Currency forwards | Using the same day count for both currencies |

## Why the marking can be trusted

- **No AI marks the AI.** Every answer is computed in code.
- **Every answer is worked out twice,** using a different method the second time.
- **The marker is tested too.** A perfect model scores 30 out of 30, and one that always falls for a trap scores 0.

## Results

<!-- RESULTS:START -->
_No AI model has been run through it yet, so there are no scores to show. `python run_eval.py run` produces them._
<!-- RESULTS:END -->

## Run it

```bash
git clone https://github.com/userVatsal/micro1-eval && cd micro1-eval
python3 -m http.server -d web 8000
```

Then open <http://localhost:8000>. The questions on the page are made from `tasks/tasks.jsonl`, and a test checks every answer choice with the same marker the models get. After changing a question, run `python3 web/build.py`; a test fails if you forget.

To test AI models:

```bash
pip install -r requirements.txt
cp .env.example .env              # then add your API keys
python run_eval.py selfcheck      # free, proves the marker works
python run_eval.py run            # calls the models and writes a report
python -m pytest -q               # 54 tests
```

A full run is about 360 calls and roughly US$5 to $30. The [full guide](docs/GUIDE.md) covers model options, scoring rules, sources and costs.

## Where things are

| Path | What's there |
| --- | --- |
| `tasks/tasks.jsonl` | The 30 questions, answers and traps |
| `quanttrap/` | Question builder, marker, model runner and reports |
| `web/` | The board game |
| `tests/` | 54 tests, including the second working-out of every answer |

Made for the micro1 hackathon, November 2026. The code was written with help from an AI coding assistant.

---

Built by **Vatsal Pareshkumar**, BSc Artificial Intelligence, De Montfort University · [GitHub](https://github.com/userVatsal) · [LinkedIn](https://linkedin.com/in/uservatsal)
