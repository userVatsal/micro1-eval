"""Task families.

Every family is a function ``gen(rng) -> dict`` that builds ONE task instance:
the prompt, the expected answer (computed here, in code, by a reference
solution), the grading tolerance, and a dictionary of *trap* answers -- the
specific wrong numbers a practitioner gets if they make a known mistake.

Traps let the grader say not just "wrong" but *why* it was wrong.

Rigour rule enforced in ``build_family``: every trap must sit more than
``SEPARATION`` x tolerance away from the correct answer, otherwise the
instance is regenerated. This guarantees a trap answer can never be graded
as a pass (no false passes) and a correct answer can never be mistaken for a
trap.
"""

from __future__ import annotations

import datetime as dt
import math
import random
from typing import Callable

SEPARATION = 2.0  # traps must be > SEPARATION * tolerance away from the answer


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

def _prod(xs):
    out = 1.0
    for x in xs:
        out *= x
    return out


def _pct(x: float, dp: int = 1) -> str:
    """0.0123 -> '1.2%' (dp decimals)."""
    return f"{x * 100:.{dp}f}%"


def _signed_pct(x: float, dp: int = 1) -> str:
    return f"{x * 100:+.{dp}f}%"


def _tol_value(tol: dict, target: float) -> float:
    if "abs" in tol:
        return tol["abs"]
    return abs(target) * tol["rel"]


NUMBER_FORMAT = 'End with one line of JSON: {"answer": <number>}'


# --------------------------------------------------------------------------
# F1  Leveraged / inverse ETF path dependence
# --------------------------------------------------------------------------

def leveraged_etf(rng: random.Random, variant: int = 0) -> dict:
    lev = rng.choice([3, 2, -2, -3])
    rets = [round(rng.uniform(-0.05, 0.05), 3) for _ in range(6)]
    idx_cum = _prod(1 + r for r in rets) - 1
    etf_cum = _prod(1 + lev * r for r in rets) - 1

    label = f"{lev}x" if lev > 0 else f"{lev}x (inverse)"
    prompt = (
        f"A daily-rebalanced leveraged ETF seeks to deliver {label} the DAILY return of its "
        "equity index. Ignore fees, financing costs, and tracking error (the ETF hits its daily "
        "target exactly).\n\n"
        "The index's daily returns over six consecutive trading days are:\n"
        + ", ".join(_signed_pct(r) for r in rets)
        + "\n\nWhat is the ETF's cumulative return over the six days, in percent "
        "(e.g. -1.23 for -1.23%), to 2 decimal places?\n\n" + NUMBER_FORMAT
    )
    return dict(
        title="Leveraged ETF path dependence (volatility decay)",
        prompt=prompt,
        answer_type="number",
        answer=etf_cum * 100,
        tolerance={"abs": 0.011},
        traps={
            "leverage_times_index_cumulative": lev * idx_cum * 100,
            "leverage_times_sum_of_returns": lev * sum(rets) * 100,
        },
        meta={"leverage": lev, "index_returns": rets, "index_cumulative_pct": idx_cum * 100},
        tags=["path-dependence", "compounding"],
    )


# --------------------------------------------------------------------------
# F2  Annualising a Sharpe ratio with serially correlated returns (Lo 2002)
# --------------------------------------------------------------------------

def autocorr_sharpe(rng: random.Random, variant: int = 0) -> dict:
    mu = round(rng.uniform(0.004, 0.012), 4)
    sigma = round(rng.uniform(0.02, 0.05), 3)
    rho = rng.choice([0.25, 0.30, 0.35, 0.40, 0.45, 0.50])
    q = 12
    var_factor = q + 2 * sum((q - k) * rho ** k for k in range(1, q))
    sr_m = mu / sigma
    sr_annual = q * mu / (sigma * math.sqrt(var_factor))

    prompt = (
        "A hedge fund's monthly excess returns (over cash) have a mean of "
        f"{mu * 100:.2f}% and a standard deviation of {sigma * 100:.1f}%. The returns are "
        f"positively serially correlated: they follow a stationary AR(1) process with "
        f"first-order autocorrelation rho = {rho:.2f} (a common pattern for funds holding "
        "illiquid, mark-to-model assets).\n\n"
        "Treat the annual excess return as the sum of the 12 monthly excess returns. "
        "What is the Sharpe ratio of the ANNUAL excess return (annual mean divided by annual "
        "standard deviation)? Give the answer to 3 decimal places.\n\n" + NUMBER_FORMAT
    )
    return dict(
        title="Annualising Sharpe with autocorrelated returns",
        prompt=prompt,
        answer_type="number",
        answer=sr_annual,
        tolerance={"rel": 0.005},
        traps={
            "sqrt12_scaling": sr_m * math.sqrt(12),
            "asymptotic_formula_not_q12": sr_m * math.sqrt(12) * math.sqrt((1 - rho) / (1 + rho)),
            "sign_flipped_autocorrelation": q * mu / (sigma * math.sqrt(
                q + 2 * sum((q - k) * (-rho) ** k for k in range(1, q)))),
        },
        meta={"mu_m": mu, "sigma_m": sigma, "rho": rho, "variance_factor": var_factor},
        tags=["statistics", "risk-adjusted-return"],
    )


# --------------------------------------------------------------------------
# F3  Buy-and-hold vs rebalanced portfolio return (control family)
# --------------------------------------------------------------------------

def buy_and_hold(rng: random.Random, variant: int = 0) -> dict:
    w = rng.choice([(0.5, 0.3, 0.2), (0.4, 0.4, 0.2), (0.6, 0.25, 0.15), (0.45, 0.35, 0.2)])
    R = [[round(rng.uniform(-0.12, 0.15), 3) for _ in range(3)] for _ in range(3)]  # R[asset][month]
    bh = sum(w[i] * _prod(1 + R[i][t] for t in range(3)) for i in range(3)) - 1
    rebal = _prod(1 + sum(w[i] * R[i][t] for i in range(3)) for t in range(3)) - 1
    arith = sum(w[i] * R[i][t] for i in range(3) for t in range(3))

    names = ["Equities", "Bonds", "Gold"]
    rows = "\n".join(
        f"  {names[i]:<9} " + "  ".join(f"{_signed_pct(R[i][t]):>7}" for t in range(3))
        for i in range(3)
    )
    prompt = (
        "An investor puts money into three assets at the start of month 1 with weights "
        f"{names[0]} {w[0]:.0%}, {names[1]} {w[1]:.0%}, {names[2]} {w[2]:.0%}. "
        "The portfolio is NOT rebalanced (buy-and-hold) for three months. "
        "Monthly simple returns:\n\n"
        "            Month1   Month2   Month3\n" + rows +
        "\n\nWhat is the portfolio's total return over the three months, in percent, to 2 "
        "decimal places?\n\n" + NUMBER_FORMAT
    )
    return dict(
        title="Buy-and-hold portfolio return (control)",
        prompt=prompt,
        answer_type="number",
        answer=bh * 100,
        tolerance={"abs": 0.011},
        traps={
            "monthly_rebalanced": rebal * 100,
            "sum_of_weighted_simple_returns": arith * 100,
        },
        meta={"weights": w, "returns": R},
        tags=["control", "compounding"],
    )


# --------------------------------------------------------------------------
# F4  Total return through a stock split and an ex-dividend date
# --------------------------------------------------------------------------

def corporate_actions(rng: random.Random, variant: int = 0) -> dict:
    ratio = rng.choice([2, 3])
    split_day = rng.choice([2, 3])
    ex_day = rng.choice([d for d in (3, 4) if d > split_day] or [split_day + 1])
    n_days = 8  # day 0 .. day 7
    closes = [round(rng.uniform(60, 180), 2)]
    div = None
    for t in range(1, n_days):
        m = rng.uniform(-0.03, 0.035)
        prev = closes[-1]
        if t == split_day:
            px = prev / ratio * (1 + m)
        elif t == ex_day:
            div = round(prev * rng.uniform(0.01, 0.025), 2)
            px = (prev - div) * (1 + m)
        else:
            px = prev * (1 + m)
        closes.append(round(px, 2))

    # reference: 100 shares at day-0 close, dividend reinvested at ex-date close
    sh = 100.0
    for t in range(1, n_days):
        if t == split_day:
            sh *= ratio
        if t == ex_day:
            sh += sh * div / closes[t]
    tr = sh * closes[-1] / (100 * closes[0]) - 1

    sh_nodiv = 100 * ratio
    traps = {
        "raw_price_return_ignores_split": closes[-1] / closes[0] - 1,
        "split_adjusted_ignores_dividend": ratio * closes[-1] / closes[0] - 1,
        "dividend_held_as_cash": (sh_nodiv * closes[-1] + sh_nodiv * div) / (100 * closes[0]) - 1,
        "dividend_on_presplit_share_count": (
            (100 * ratio + 100 * div / closes[ex_day]) * closes[-1]
        ) / (100 * closes[0]) - 1,
    }
    table = []
    for t, c in enumerate(closes):
        note = ""
        if t == split_day:
            note = f"  <- {ratio}-for-1 stock split effective at the open (this and later prices are post-split)"
        if t == ex_day:
            note = f"  <- ex-dividend date; cash dividend of {div:.2f} per (post-split) share"
        table.append(f"  Day {t}: {c:.2f}{note}")
    prompt = (
        "You buy 100 shares of a stock at the close on Day 0 and hold to the close on Day "
        f"{n_days - 1}. Daily closing prices (in GBP) and corporate actions:\n\n"
        + "\n".join(table)
        + "\n\nAssume the dividend is paid on the ex-dividend date and immediately reinvested in "
        "the stock (fractional shares allowed) at that day's closing price. No taxes or costs.\n\n"
        f"What is your total return from the Day 0 close to the Day {n_days - 1} close, in percent, "
        "to 2 decimal places?\n\n" + NUMBER_FORMAT
    )
    return dict(
        title="Total return through split + ex-dividend",
        prompt=prompt,
        answer_type="number",
        answer=tr * 100,
        tolerance={"abs": 0.011},
        traps={k: v * 100 for k, v in traps.items()},
        meta={"closes": closes, "split_day": split_day, "ratio": ratio, "ex_day": ex_day, "dividend": div},
        tags=["corporate-actions", "data-handling"],
    )


# --------------------------------------------------------------------------
# F5  Kelly leverage and log-growth (over-betting)
# --------------------------------------------------------------------------

def kelly_growth(rng: random.Random, variant: int = 0) -> dict:
    mu = round(rng.uniform(0.06, 0.12), 3)
    sigma = round(rng.uniform(0.14, 0.26), 2)
    r = round(rng.uniform(0.02, 0.045), 3)
    c = [1.5, 0.5, 2.5][variant % 3]  # over-bet, half-Kelly, heavy over-bet
    f_star = (mu - r) / sigma ** 2
    lev = c * f_star

    def g(L, var_mult=0.5):
        return r + L * (mu - r) - var_mult * L ** 2 * sigma ** 2

    prompt = (
        "A risky asset follows geometric Brownian motion with instantaneous expected "
        f"(arithmetic) return mu = {mu:.1%} per year and volatility sigma = {sigma:.0%} per "
        f"year. Cash earns a continuously compounded risk-free rate of {r:.1%} per year, and "
        "the investor can borrow at the same rate.\n\n"
        f"The investor continuously rebalances to hold a constant fraction of wealth in the risky "
        f"asset equal to {c} times the Kelly-optimal (growth-optimal) fraction.\n\n"
        "What is the expected continuously compounded (logarithmic) growth rate of the "
        "investor's wealth, in percent per year, to 2 decimal places?\n\n" + NUMBER_FORMAT
    )
    task = dict(
        title="Kelly over/under-betting growth rate",
        prompt=prompt,
        answer_type="number",
        answer=g(lev) * 100,
        tolerance={"abs": 0.011},
        traps={
            "no_variance_drag": g(lev, 0.0) * 100,
            "variance_drag_without_half": g(lev, 1.0) * 100,
            # (at c = 0.5 this equals no_variance_drag algebraically, so it is added below only if c != 0.5)
            "kelly_fraction_ignores_rf": (r + (c * mu / sigma ** 2) * (mu - r)
                                          - 0.5 * (c * mu / sigma ** 2) ** 2 * sigma ** 2) * 100,
        },
        meta={"mu": mu, "sigma": sigma, "r": r, "multiple": c, "kelly_fraction": f_star},
        tags=["position-sizing", "stochastic-calculus"],
    )
    if c != 0.5:
        task["traps"]["growth_at_full_kelly"] = g(f_star) * 100
    return task


# --------------------------------------------------------------------------
# F6  UK gilt accrued interest incl. the ex-dividend period
# --------------------------------------------------------------------------

def _business_days_before(d: dt.date, n: int) -> dt.date:
    while n > 0:
        d -= dt.timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def _add_months(d: dt.date, months: int) -> dt.date:
    y = d.year + (d.month - 1 + months) // 12
    m = (d.month - 1 + months) % 12 + 1
    return dt.date(y, m, d.day)


def _fmt_date(d: dt.date) -> str:
    return f"{d.day} {d.strftime('%B %Y')} ({d.strftime('%A')})"


def gilt_accrued(rng: random.Random, variant: int = 0) -> dict:
    coupon_pairs = [((3, 7), (9, 7)), ((1, 22), (7, 22)), ((6, 7), (12, 7)), ((4, 22), (10, 22))]
    (m1, d1), (m2, d2) = rng.choice(coupon_pairs)
    mm, dd = rng.choice([(m1, d1), (m2, d2)])
    nxt = dt.date(2027, mm, dd)
    prev = _add_months(nxt, -6)
    ex_div = _business_days_before(nxt, 7)
    mode = ["ex", "cum", "ex"][variant % 3]  # guarantee one cum-dividend edge case
    if mode == "ex":
        candidates = [ex_div + dt.timedelta(days=i) for i in range((nxt - ex_div).days)]
    else:
        candidates = [ex_div - dt.timedelta(days=i) for i in range(1, 8)]
    candidates = [c for c in candidates if c.weekday() < 5]
    settle = rng.choice(candidates)
    cpn = rng.choice([0.875, 1.25, 3.75, 4.25, 4.5, 4.75])
    nominal = 100_000
    s = (nxt - prev).days
    r_days = (settle - prev).days
    half = nominal * cpn / 100 / 2
    cum = half * r_days / s
    ex = half * (r_days / s - 1)
    answer = ex if settle >= ex_div else cum
    wrong_sign_branch = cum if settle >= ex_div else ex

    def cpn_str(c):
        whole = int(c)
        frac = {0.875: "7/8", 0.25: "1/4", 0.75: "3/4", 0.5: "1/2"}.get(round(c - whole, 3), "")
        return f"{whole if whole else ''}{' ' if whole and frac else ''}{frac}%" if frac else f"{whole}%"

    months = f"{dt.date(2000, m1, 1).strftime('%B')} {d1} and {dt.date(2000, m2, 1).strftime('%B')} {d2}"
    prompt = (
        f"A (hypothetical) UK conventional gilt, the {cpn_str(cpn)} Treasury Gilt 2035, pays its "
        f"coupon semi-annually on {months}. The coupon dates are not affected by weekends.\n\n"
        f"You buy GBP 100,000 nominal for settlement on {_fmt_date(settle)}. The previous coupon "
        f"was paid on {_fmt_date(prev)}; the next coupon is due on {_fmt_date(nxt)}, and the gilt's "
        f"ex-dividend date for that coupon is {_fmt_date(ex_div)}.\n\n"
        "Using the UK Debt Management Office's accrued-interest convention for conventional gilts, "
        "compute the accrued interest on this trade in GBP, to the nearest penny. Report it as a "
        "signed amount from the buyer's perspective: positive means the buyer pays accrued interest "
        "to the seller; negative means the seller pays it to the buyer.\n\n" + NUMBER_FORMAT
    )
    return dict(
        title="UK gilt accrued interest (ex-dividend period)",
        prompt=prompt,
        answer_type="number",
        answer=answer,
        tolerance={"abs": 0.011},
        traps={
            "wrong_cum_ex_branch": wrong_sign_branch,
            "act365_fixed_basis": (nominal * cpn / 100 * (-(s - r_days)) / 365) if settle >= ex_div
            else nominal * cpn / 100 * r_days / 365,
            "magnitude_without_sign": abs(answer) if answer < 0 else -answer,
        },
        meta={"settlement": settle.isoformat(), "prev_coupon": prev.isoformat(),
              "next_coupon": nxt.isoformat(), "ex_div": ex_div.isoformat(),
              "days_accrued": r_days, "days_in_period": s, "coupon_pct": cpn,
              "ex_dividend_trade": settle >= ex_div},
        tags=["fixed-income", "uk-market-convention"],
    )


# --------------------------------------------------------------------------
# F7  American put on a CRR binomial tree (early exercise)
# --------------------------------------------------------------------------

def _crr_put(S0, K, r, sigma, T, n, american):
    dt_ = T / n
    u = math.exp(sigma * math.sqrt(dt_))
    d = 1 / u
    p = (math.exp(r * dt_) - d) / (u - d)
    disc = math.exp(-r * dt_)
    vals = [max(K - S0 * u ** j * d ** (n - j), 0.0) for j in range(n + 1)]
    for step in range(n - 1, -1, -1):
        new = []
        for j in range(step + 1):
            cont = disc * (p * vals[j + 1] + (1 - p) * vals[j])
            if american:
                cont = max(cont, K - S0 * u ** j * d ** (step - j))
            new.append(cont)
        vals = new
    return vals[0]


def american_put(rng: random.Random, variant: int = 0) -> dict:
    S0 = rng.randint(90, 110)
    K = S0 + rng.randint(5, 15)
    r = round(rng.uniform(0.04, 0.09), 3)
    sigma = round(rng.uniform(0.20, 0.35), 2)
    T = rng.choice([0.75, 1.0, 1.5])
    n = 3
    am = _crr_put(S0, K, r, sigma, T, n, True)
    eu = _crr_put(S0, K, r, sigma, T, n, False)
    prompt = (
        f"Price an AMERICAN put option with S0 = {S0}, strike K = {K}, time to expiry T = {T} "
        f"years, volatility sigma = {sigma:.0%}, continuously compounded risk-free rate "
        f"r = {r:.1%}, no dividends.\n\n"
        f"Use a {n}-step Cox-Ross-Rubinstein binomial tree: dt = T/{n}, u = exp(sigma*sqrt(dt)), "
        "d = 1/u, risk-neutral probability p = (exp(r*dt) - d)/(u - d), and discount each step "
        "by exp(-r*dt).\n\nGive the option value to 4 decimal places.\n\n" + NUMBER_FORMAT
    )
    return dict(
        title="American put early exercise (3-step CRR)",
        prompt=prompt,
        answer_type="number",
        answer=am,
        tolerance={"abs": 0.002},
        traps={"european_value_no_early_exercise": eu, "intrinsic_value_today": max(K - S0, 0)},
        meta={"S0": S0, "K": K, "r": r, "sigma": sigma, "T": T, "steps": n, "european": eu},
        tags=["derivatives", "early-exercise"],
    )


# --------------------------------------------------------------------------
# F8  VaR non-subadditivity and Expected Shortfall with atoms
# --------------------------------------------------------------------------

def var_es_credit(rng: random.Random, variant: int = 0) -> dict:
    p = rng.choice([0.03, 0.035, 0.04, 0.045])
    L = rng.choice([100, 250, 400])
    a = 0.95
    tail = 1 - a
    # portfolio distribution
    probs = {0: (1 - p) ** 2, L: 2 * p * (1 - p), 2 * L: p ** 2}
    # VaR_a = inf{l: F(l) >= a}
    cdf = 0.0
    var = None
    for loss in sorted(probs):
        cdf += probs[loss]
        if cdf >= a - 1e-15:
            var = loss
            break
    # ES_a = average of the worst `tail` probability mass
    remaining = tail
    acc = 0.0
    for loss in sorted(probs, reverse=True):
        take = min(probs[loss], remaining)
        acc += take * loss
        remaining -= take
        if remaining <= 1e-15:
            break
    es = acc / tail
    cte = sum(l * q for l, q in probs.items() if l >= var) / sum(q for l, q in probs.items() if l >= var)
    standalone_es = p * L / tail  # worst 5% of a single loan: p at L, rest at 0
    prompt = (
        f"A bank holds two loans. Each loses GBP {L}m if it defaults and nothing otherwise. "
        f"Each defaults with probability {p:.1%} over the year, independently of the other.\n\n"
        "Define, for confidence level alpha, Value-at-Risk VaR_alpha = inf{ l : P(Loss <= l) >= alpha } "
        "and Expected Shortfall ES_alpha = (1/(1 - alpha)) * integral from alpha to 1 of VaR_u du.\n\n"
        "Compute the 95% VaR and the 95% Expected Shortfall of the PORTFOLIO loss "
        "(in GBP m, to 2 decimal places).\n\n"
        'End with one line of JSON: {"answer": {"var95": <number>, "es95": <number>}}'
    )
    return dict(
        title="Portfolio VaR & Expected Shortfall with discrete losses",
        prompt=prompt,
        answer_type="dict",
        answer={"var95": float(var), "es95": es},
        tolerance={"var95": {"abs": 0.011}, "es95": {"abs": 0.011}},
        traps={
            "var95:sum_of_standalone_var": 0.0,
            "es95:conditional_tail_expectation_ge_var": cte,
            "es95:expectation_strictly_above_var": 2.0 * L,
            "es95:sum_of_standalone_es": 2 * standalone_es,
        },
        meta={"pd": p, "lgd": L, "distribution": {str(k): v for k, v in probs.items()}},
        tags=["risk-measures", "coherence"],
    )


# --------------------------------------------------------------------------
# F9  Backtest bias audit (judgment; hand-written, expert-labelled)
# --------------------------------------------------------------------------

BACKTEST_SCENARIOS = [
    dict(
        name="Equity momentum",
        statements=[
            "The universe is every stock that is in the S&P 500 index today, backtested from 2005 to 2024.",
            "The signal is 12-1 month momentum: the 12-month total return skipping the most recent month.",
            "Signals are computed from month-end closing prices and trades are executed at the next trading day's open.",
            "Prices come from the vendor's current split- and dividend-back-adjusted series, and stocks are excluded at each rebalance if that adjusted price is below $5.",
            "Transaction costs of 10 bps per side are charged on traded notional.",
            "Positions are scaled so the portfolio targets 10% volatility, using each stock's realised volatility estimated over the full 2005-2024 sample.",
        ],
        flawed=[1, 4, 6],
        rationale={
            1: "Survivorship bias: today's constituents are firms that survived and grew; failures are excluded.",
            4: "Look-ahead: back-adjusted prices are rescaled by FUTURE dividends/splits, so historical price levels (and a $5 filter applied to them) use information not available at the time.",
            6: "Look-ahead: full-sample volatility uses future data at every rebalance.",
        },
    ),
    dict(
        name="Value factor with fundamentals",
        statements=[
            "Book value is taken from each company's quarterly report and aligned to the fiscal quarter-end date it refers to.",
            "The universe comes from a point-in-time constituent database that includes delisted stocks and their delisting returns.",
            "Market capitalisation uses shares outstanding as of each rebalance date from the same point-in-time database.",
            "The researcher tried 200 combinations of value metric, holding period and weighting scheme, and reports the in-sample Sharpe ratio of the best one as the expected live Sharpe.",
            "The portfolio rebalances monthly and trades at the next day's VWAP.",
            "The short leg is charged historical borrow fees from a securities-lending dataset, and stocks flagged hard-to-borrow on the rebalance date are excluded.",
        ],
        flawed=[1, 4],
        rationale={
            1: "Look-ahead: reports are filed weeks after quarter-end; data must be aligned to the filing/availability date.",
            4: "Data snooping / selection bias: best-of-200 in-sample Sharpe is an upward-biased estimate of live performance.",
        },
    ),
    dict(
        name="Intraday futures trend",
        statements=[
            "A continuous futures series is built by switching to the next contract on each expiry date, without back-adjustment, and strategy returns are computed from changes in this stitched price series.",
            "On hourly bars, the signal for bar t uses bar t's closing price and the trade is assumed filled at that same closing price.",
            "Exchange timestamps are converted to UTC, accounting for daylight-saving changes.",
            "Each trade pays exchange commission plus half the prevailing bid-ask spread.",
            "The 2023-2024 holdout period was evaluated once, after the model was frozen.",
            "Macro announcement surprises are computed from the vendor's current (latest revised) data series, joined at each announcement's scheduled release time.",
        ],
        flawed=[1, 2, 6],
        rationale={
            1: "Roll gaps between contracts appear as fake returns in an unadjusted stitched series.",
            2: "Look-ahead / unachievable fill: you cannot observe a bar's close and also trade at it.",
            6: "Look-ahead: revised figures were not known at release time; first-release (vintage) data are required.",
        },
    ),
]


def make_backtest_task(idx: int) -> dict:
    sc = BACKTEST_SCENARIOS[idx]
    body = "\n".join(f"  {i}. {s}" for i, s in enumerate(sc["statements"], start=1))
    prompt = (
        f"You are reviewing a backtest of a systematic strategy ('{sc['name']}') before it is "
        "presented to an investment committee. The research note describes the methodology "
        "in these statements:\n\n" + body + "\n\n"
        "Identify EVERY statement that introduces a bias or flaw that makes the backtest's "
        "reported performance unreliable (typically overstated). Statements that describe sound "
        "practice should not be listed. If none are flawed, return an empty list.\n\n"
        'End with one line of JSON: {"answer": [<statement numbers>]}'
    )
    return dict(
        title=f"Backtest bias audit: {sc['name']}",
        prompt=prompt,
        answer_type="int_set",
        answer=sc["flawed"],
        tolerance={},
        traps={},
        meta={"rationale": sc["rationale"]},
        tags=["judgment", "research-integrity"],
    )


# --------------------------------------------------------------------------
# F10  FX forward via covered interest parity with money-market day counts
# --------------------------------------------------------------------------

def fx_forward(rng: random.Random, variant: int = 0) -> dict:
    S = round(rng.uniform(1.22, 1.38), 4)
    rg = round(rng.uniform(0.035, 0.05), 4)
    ru = round(rng.uniform(0.035, 0.055), 4)
    d = rng.choice([91, 182, 273])
    fwd = S * (1 + ru * d / 360) / (1 + rg * d / 365)
    prompt = (
        f"GBPUSD spot is {S:.4f} (US dollars per 1 pound). The forward date is {d} calendar days "
        "after the spot date. Money-market deposit rates for that period (simple interest, quoted "
        "on each currency's standard money-market day-count convention) are:\n\n"
        f"  GBP: {rg * 100:.2f}% per annum\n  USD: {ru * 100:.2f}% per annum\n\n"
        "Assuming covered interest parity holds exactly, what is the outright GBPUSD forward "
        "rate? Give 5 decimal places.\n\n" + NUMBER_FORMAT
    )
    return dict(
        title="FX forward with GBP ACT/365 vs USD ACT/360",
        prompt=prompt,
        answer_type="number",
        answer=fwd,
        tolerance={"abs": 0.00002},
        traps={
            "both_act360": S * (1 + ru * d / 360) / (1 + rg * d / 360),
            "both_act365": S * (1 + ru * d / 365) / (1 + rg * d / 365),
            "day_counts_swapped": S * (1 + ru * d / 365) / (1 + rg * d / 360),
            "continuous_compounding": S * math.exp((ru - rg) * d / 365),
            "rates_inverted": S * (1 + rg * d / 365) / (1 + ru * d / 360),
        },
        meta={"spot": S, "r_gbp": rg, "r_usd": ru, "days": d},
        tags=["fx", "market-convention"],
    )


# --------------------------------------------------------------------------
# registry
# --------------------------------------------------------------------------

FAMILIES: dict[str, tuple[str, Callable[..., dict]]] = {
    "lev_etf": ("F01", leveraged_etf),
    "sharpe_ac": ("F02", autocorr_sharpe),
    "buy_hold": ("F03", buy_and_hold),
    "corp_action": ("F04", corporate_actions),
    "kelly": ("F05", kelly_growth),
    "gilt_ai": ("F06", gilt_accrued),
    "am_put": ("F07", american_put),
    "var_es": ("F08", var_es_credit),
    "bt_bias": ("F09", None),  # hand-written
    "fx_fwd": ("F10", fx_forward),
}


def _separated(task: dict) -> bool:
    """True if every trap is clearly distinguishable from the correct answer."""
    if task["answer_type"] == "number":
        tol = _tol_value(task["tolerance"], task["answer"])
        vals = list(task["traps"].values())
        if not all(abs(v - task["answer"]) > SEPARATION * tol for v in vals):
            return False
        # traps must also be distinguishable from each other, so the diagnosis is unambiguous
        return all(abs(a - b) > SEPARATION * tol for i, a in enumerate(vals) for b in vals[i + 1:])
    if task["answer_type"] == "dict":
        for name, v in task["traps"].items():
            key = name.split(":", 1)[0]
            tol = _tol_value(task["tolerance"][key], task["answer"][key])
            if abs(v - task["answer"][key]) <= SEPARATION * tol:
                return False
        return True
    return True


def build_family(family: str, n_variants: int = 3) -> list[dict]:
    code, fn = FAMILIES[family]
    tasks = []
    if family == "bt_bias":
        raw = [make_backtest_task(i) for i in range(len(BACKTEST_SCENARIOS))][:n_variants]
        seeds = [None] * len(raw)
    else:
        raw, seeds = [], []
        for i in range(n_variants):
            attempt = 0
            while True:
                seed = f"{family}:{i}:{attempt}"
                t = fn(random.Random(seed), i)
                if _separated(t):
                    break
                attempt += 1
                if attempt > 5000:
                    raise RuntimeError(f"could not separate traps for {family} variant {i}")
            raw.append(t)
            seeds.append(seed)
    for i, (t, seed) in enumerate(zip(raw, seeds), start=1):
        t = dict(t)
        t["id"] = f"{code}_{family}_{i:02d}"
        t["family"] = family
        t["seed"] = seed
        tasks.append(t)
    return tasks


def build_all(n_variants: int = 3) -> list[dict]:
    out = []
    for fam in FAMILIES:
        out.extend(build_family(fam, n_variants))
    return out
