"""Writes questions.js for the web page from tasks/tasks.jsonl. Run after changing the tasks:

    python web/build.py            # rebuild
    python web/build.py --check    # fail if questions.js is out of date (used by the tests)

The page shows each task in plainer words, with the real answer next to the wrong answers that known
mistakes produce. Every number comes from the task file. Nothing is retyped here.
"""
import json
import random
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Trap name -> what the person did wrong. Only these are offered as choices.
TRAPS = {
    "F01": {"leverage_times_index_cumulative": "You multiplied the market's six-day total. The fund resets every day, so each day builds on the last.",
            "leverage_times_sum_of_returns": "You added up the daily moves. Returns multiply, they don't add."},
    "F02": {"sqrt12_scaling": "You scaled up with the usual square root of 12. That only works when one month tells you nothing about the next.",
            "asymptotic_formula_not_q12": "You used a shortcut meant for very long periods, not 12 months.",
            "sign_flipped_autocorrelation": "You assumed good months are followed by bad ones. Here it's the other way round."},
    "F03": {"monthly_rebalanced": "You reset the mix every month. This investor never touched it, so winners grew into a bigger share.",
            "sum_of_weighted_simple_returns": "You added the monthly returns. They need to multiply."},
    "F04": {"raw_price_return_ignores_split": "You only compared the two prices. The split gave you more shares, so the lower price isn't a loss.",
            "split_adjusted_ignores_dividend": "You forgot the dividend.",
            "dividend_on_presplit_share_count": "You counted the dividend on your old number of shares. It came after the split."},
    "F05": {"no_variance_drag": "You forgot that big swings eat into growth. Losing 50% needs a 100% gain to recover.",
            "variance_drag_without_half": "You took off twice as much as you should for the swings.",
            "kelly_fraction_ignores_rf": "You sized the bet without taking off what cash pays."},
    "F06": {"wrong_cum_ex_branch": "You mixed up who gets the next payment. It depends on whether you bought before the cut-off date.",
            "act365_fixed_basis": "You counted days out of 365. UK government bonds use the real number of days between payments.",
            "magnitude_without_sign": "Right amount, wrong person paying."},
    "F07": {"european_value_no_early_exercise": "You assumed it can only be used on the last day. Being able to use it early makes it worth more.",
            "intrinsic_value_today": "That's what you'd get by using it right now. The chance to wait is worth something too."},
    "F08": {"es95:conditional_tail_expectation_ge_var": "You averaged every outcome where a loan fails. That covers more than the worst 5%.",
            "es95:expectation_strictly_above_var": "You only counted both loans failing. That's far rarer than 5%.",
            "es95:sum_of_standalone_es": "You added the two loans' risks, as if they always fail together."},
    "F10": {"both_act360": "You used a 360-day year for both. Pounds use 365.",
            "day_counts_swapped": "You had the day counts the wrong way round. Pounds use 365 days, dollars use 360.",
            "rates_inverted": "You swapped the two interest rates."},
}
LESSON = {
    "F01": "The fund resets every day, so gains and losses build on each other.",
    "F02": "Months that follow each other make the yearly risk bigger than the usual shortcut says.",
    "F03": "Left alone, the winners grow into a bigger share of the pot.",
    "F04": "You count the extra shares from the split and the dividend put back in.",
    "F05": "Growth is the average return minus a charge for the swings.",
    "F06": "Who pays depends on the cut-off date, and the days are counted exactly.",
    "F07": "Being able to use it early adds value, and the price tree counts that.",
    "F08": "The worst 5% is mostly one loan failing, with a small slice of both.",
    "F09": "A flawed test makes a strategy look better than it is.",
    "F10": "Pounds count a 365-day year and dollars a 360-day one. Small gap, real money.",
}
TITLES = {"F01": "The daily fund", "F02": "Months that follow", "F03": "Buy and forget", "F04": "The share split", "F05": "The bet size",
          "F06": "The bond", "F07": "The early exit", "F08": "Two loans", "F09": "The flawed test", "F10": "Pounds to dollars"}
ORDER = ["F01", "F03", "F04", "F10", "F08", "F09", "F06", "F05", "F07", "F02"]


def signed(x: float) -> str:
    return f"{x * 100:+.1f}%"


def day(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day} {d:%b %Y}"


def num(x: float) -> str:
    return f"{x:g}"


def ask(task: dict) -> tuple[str, list, str, int, str]:
    """Plain question, rows of data, what to choose, decimal places, number style."""
    m, fam = task["meta"], task["id"][:3]
    if fam == "F01":
        much = {2: "twice", 3: "three times"}[abs(m["leverage"])]
        way = ", in the opposite direction" if m["leverage"] < 0 else ""
        return (f"Every single day, a fund moves {much} as much as the market{way}.", [["The market, day by day", "  ".join(map(signed, m["index_returns"]))]],
                "What did the fund make over the six days?", 2, "pct")
    if fam == "F02":
        return ("A fund's months follow each other: a good one is often followed by another.",
                [["Average month, above cash", f"{m['mu_m'] * 100:.2f}%"], ["Typical monthly swing", f"{m['sigma_m'] * 100:.1f}%"],
                 ["Link between months (autocorrelation)", f"{m['rho']:.2f}"]],
                "What is its yearly Sharpe ratio, the return for each unit of risk?", 3, "num")
    if fam == "F03":
        rows = [[f"{n}, {w * 100:.0f}%", "  ".join(map(signed, r))] for n, w, r in zip(("Equities", "Bonds", "Gold"), m["weights"], m["returns"])]
        return ("You split your money three ways, then don't touch it for three months.", rows, "What did you make in total?", 2, "pct")
    if fam == "F04":
        c = m["closes"]
        total = (m["ratio"] * (1 + m["dividend"] / c[m["ex_day"]]) * c[-1] / c[0] - 1) * 100
        assert abs(total - task["answer"]) < 1e-6, "the short version leaves out something the answer needs"
        return ("You buy a share and hold it for a week.",
                [["You pay", f"£{c[0]:.2f}"], [f"Day {m['split_day']}", f"Each share splits into {m['ratio']}"],
                 [f"Day {m['ex_day']}", f"£{m['dividend']:.2f} dividend a share, put back in at £{c[m['ex_day']]:.2f}"], ["Price at the end", f"£{c[-1]:.2f}"]],
                "What did you really make?", 2, "pct")
    if fam == "F05":
        return (f"There's a perfect bet size for growing money, called Kelly. You bet {num(m['multiple'])} times that, borrowing if you need to.",
                [["Average return", f"{m['mu'] * 100:.1f}% a year"], ["Swings (volatility)", f"{m['sigma'] * 100:.0f}% a year"], ["Cash pays, loans cost", f"{m['r'] * 100:.1f}% a year"]],
                "How fast does your money grow each year?", 2, "pct")
    if fam == "F06":
        return ("You buy £100,000 of a UK government bond between two interest payments.",
                [["Interest", f"{num(m['coupon_pct'])}% a year, in two halves"], ["Last payment", day(m["prev_coupon"])], ["You buy on", day(m["settlement"])],
                 ["Cut-off date", f"{day(m['ex_div'])}. Buy on or after it and the seller keeps the next payment"], ["Next payment", day(m["next_coupon"])]],
                "Who pays whom for the interest so far?", 2, "gbp")
    if fam == "F07":
        return (f"You hold the right to sell a share for {m['K']} on any day in the next {num(m['T'])} years.",
                [["Share price now", str(m["S0"])], ["Swings (volatility)", f"{m['sigma'] * 100:.0f}% a year"], ["Interest rate", f"{m['r'] * 100:.1f}%"]],
                "What is that right worth, using a three-step price tree?", 4, "num")
    if fam == "F08":
        return ("A bank makes two separate loans.", [["Chance each one fails", f"{m['pd'] * 100:.1f}%"], ["Lost if it fails", f"£{m['lgd']}m"]],
                "In the worst 5% of outcomes, how much does the bank lose on average?", 2, "gbpm")
    return ("You agree today to swap pounds for dollars later. Banks set the rate from the interest in each country.",
            [["£1 today", f"${m['spot']:.4f}"], ["Interest in pounds", f"{m['r_gbp'] * 100:.2f}%"], ["Interest in dollars", f"{m['r_usd'] * 100:.2f}%"], ["Days until the swap", str(m["days"])]],
            "What rate should the bank quote?", 5, "usd")


def show(x: float, places: int, style: str) -> str:
    n = f"{abs(x):,.{places}f}"
    sign = "-" if x < 0 else ""
    return {"pct": f"{sign}{n}%", "num": f"{sign}{n}", "gbpm": f"{sign}£{n}m", "usd": f"{sign}${n}",
            "gbp": f"You pay £{n}" if x > 0 else f"Seller pays you £{n}"}[style]


def question(task: dict) -> dict:
    fam = task["id"][:3]
    exact = re.sub(r"\n+End with[^\n]*(\n[\s\S]*)?$", "", task["prompt"])
    base = {"id": task["id"], "title": TITLES[fam], "lesson": LESSON[fam], "exact": exact}
    if task["answer_type"] == "int_set":
        why = task["meta"]["rationale"]
        said = re.findall(r"^\s+\d+\. (.+)$", task["prompt"], flags=re.M)
        return base | {"intro": "Someone tested a trading strategy on old data. Parts of the test are wrong, which makes the results look too good.",
                       "data": [], "ask": "Tap every step that's a mistake.",
                       "steps": [{"text": t, "why": why.get(str(i))} for i, t in enumerate(said, 1)]}
    intro, data, what, places, style = ask(task)
    answer = task["answer"]["es95"] if fam == "F08" else task["answer"]
    picks = [(answer, None, None)] + [(task["traps"][k], k, text) for k, text in TRAPS[fam].items() if k in task["traps"]]
    choices, seen = [], set()
    for value, trap, text in picks:
        label = show(value, places, style)
        if label not in seen:
            seen.add(label)
            choices.append({"label": label, "value": round(value, places), "trap": trap, "text": text})
    random.Random(task["id"]).shuffle(choices)
    return base | {"intro": intro, "data": data, "ask": what, "choices": choices}


def questions() -> list[dict]:
    lines = (ROOT / "tasks/tasks.jsonl").read_text(encoding="utf-8").splitlines()
    tasks = sorted(map(json.loads, lines), key=lambda t: (t["id"][-2:], ORDER.index(t["id"][:3])))
    return [question(t) for t in tasks]


def build() -> str:
    return ("// Made by web/build.py from tasks/tasks.jsonl. Don't edit by hand.\n"
            f"export default {json.dumps(questions(), ensure_ascii=False, indent=1)};\n")


if __name__ == "__main__":
    out, text = ROOT / "web" / "questions.js", build()
    if "--check" in sys.argv:
        if not out.exists() or out.read_text(encoding="utf-8") != text:
            sys.exit("web/questions.js is out of date. Run: python web/build.py")
        print("web/questions.js is up to date")
    else:
        out.write_text(text, encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)}")
