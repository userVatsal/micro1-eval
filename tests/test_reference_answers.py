"""Re-derive every reference answer with an INDEPENDENT method.

The task generators compute answers one way; these tests compute them a
different way (brute force, numerical integration, simulation of holdings,
covariance-matrix sums, hand calculation). Agreement is evidence the expected
answers are right, which is what stops the grader producing false fails.
"""

import datetime as dt
import math

import pytest

from quanttrap.families import build_all

TASKS = build_all()
BY_FAM = {}
for t in TASKS:
    BY_FAM.setdefault(t["family"], []).append(t)


def test_thirty_tasks_ten_families():
    assert len(TASKS) == 30
    assert len(BY_FAM) == 10
    assert len({t["id"] for t in TASKS}) == 30


def test_build_is_deterministic():
    assert build_all() == build_all()


@pytest.mark.parametrize("t", BY_FAM["lev_etf"], ids=lambda t: t["id"])
def test_leveraged_etf_by_nav_simulation(t):
    nav = 100.0
    for r in t["meta"]["index_returns"]:
        nav += nav * t["meta"]["leverage"] * r  # rebalance daily to target exposure
    assert nav / 100 - 1 == pytest.approx(t["answer"] / 100, abs=1e-12)


@pytest.mark.parametrize("t", BY_FAM["sharpe_ac"], ids=lambda t: t["id"])
def test_sharpe_by_covariance_matrix(t):
    m = t["meta"]
    q = 12
    var = sum(m["sigma_m"] ** 2 * m["rho"] ** abs(i - j) for i in range(q) for j in range(q))
    assert q * m["mu_m"] / math.sqrt(var) == pytest.approx(t["answer"], rel=1e-12)


@pytest.mark.parametrize("t", BY_FAM["buy_hold"], ids=lambda t: t["id"])
def test_buy_and_hold_by_tracking_holdings(t):
    w, R = t["meta"]["weights"], t["meta"]["returns"]
    holdings = [100 * wi for wi in w]
    for month in range(3):
        holdings = [h * (1 + R[i][month]) for i, h in enumerate(holdings)]
    assert sum(holdings) / 100 - 1 == pytest.approx(t["answer"] / 100, abs=1e-12)


@pytest.mark.parametrize("t", BY_FAM["corp_action"], ids=lambda t: t["id"])
def test_total_return_index_method(t):
    m = t["meta"]
    c = m["closes"]
    idx = 1.0
    for d in range(1, len(c)):
        prev = c[d - 1] / m["ratio"] if d == m["split_day"] else c[d - 1]
        div = m["dividend"] if d == m["ex_day"] else 0.0
        idx *= (c[d] + div) / prev
    assert idx - 1 == pytest.approx(t["answer"] / 100, abs=1e-10)


@pytest.mark.parametrize("t", BY_FAM["kelly"], ids=lambda t: t["id"])
def test_kelly_numerically(t):
    m = t["meta"]
    mu, s, r = m["mu"], m["sigma"], m["r"]

    def g(L):
        return r + L * (mu - r) - 0.5 * L * L * s * s

    # Kelly fraction is the numerical argmax of g
    grid = [i / 10000 for i in range(0, 100000)]
    best = max(grid, key=g)
    assert best == pytest.approx(m["kelly_fraction"], abs=1e-3)
    # twice Kelly earns exactly the risk-free rate (classic sanity identity)
    assert g(2 * m["kelly_fraction"]) == pytest.approx(r, abs=1e-12)
    assert g(m["multiple"] * m["kelly_fraction"]) * 100 == pytest.approx(t["answer"], abs=1e-10)


def test_gilt_hand_calculations():
    # Independent hand calculation of each instance from its stated dates.
    for t in BY_FAM["gilt_ai"]:
        m = t["meta"]
        prev, nxt, settle = (dt.date.fromisoformat(m[k]) for k in ("prev_coupon", "next_coupon", "settlement"))
        ex = dt.date.fromisoformat(m["ex_div"])
        coupon_cash = 100_000 * m["coupon_pct"] / 100 / 2
        if settle >= ex:  # ex-dividend: buyer is compensated for days until the coupon
            expected = -coupon_cash * (nxt - settle).days / (nxt - prev).days
        else:
            expected = coupon_cash * (settle - prev).days / (nxt - prev).days
        assert t["answer"] == pytest.approx(expected, abs=1e-9)
    # ex-div date is 7 business days before the coupon (weekdays only)
    for t in BY_FAM["gilt_ai"]:
        ex = dt.date.fromisoformat(t["meta"]["ex_div"])
        nxt = dt.date.fromisoformat(t["meta"]["next_coupon"])
        bdays = sum(1 for i in range(1, (nxt - ex).days) if (ex + dt.timedelta(days=i)).weekday() < 5)
        assert bdays == 6 and ex.weekday() < 5  # 6 business days strictly between => ex is the 7th
    # the set must contain both an ex-dividend and a cum-dividend trade
    kinds = {t["meta"]["ex_dividend_trade"] for t in BY_FAM["gilt_ai"]}
    assert kinds == {True, False}


def test_gilt_worked_example():
    # 3.75% gilt, coupons 7 Mar / 7 Sep, settle 25 Feb 2027 on the ex-div date:
    # 10 days to the coupon, 181-day period -> -(1875) * 10/181 = -103.59
    t = BY_FAM["gilt_ai"][0]
    assert round(t["answer"], 2) == -103.59


def _american_put_explicit_tree(S0, K, r, sigma, T, n):
    """Independent implementation: build every node explicitly in a dict."""
    dt_ = T / n
    u = math.exp(sigma * math.sqrt(dt_))
    d = 1 / u
    p = (math.exp(r * dt_) - d) / (u - d)
    node = {}
    for i in range(n, -1, -1):
        for ups in range(i + 1):
            S = S0 * (u ** ups) * (d ** (i - ups))
            exercise = max(K - S, 0.0)
            if i == n:
                node[(i, ups)] = exercise
            else:
                hold = math.exp(-r * dt_) * (p * node[(i + 1, ups + 1)] + (1 - p) * node[(i + 1, ups)])
                node[(i, ups)] = max(hold, exercise)
    return node[(0, 0)]


@pytest.mark.parametrize("t", BY_FAM["am_put"], ids=lambda t: t["id"])
def test_american_put_independent_tree(t):
    m = t["meta"]
    v = _american_put_explicit_tree(m["S0"], m["K"], m["r"], m["sigma"], m["T"], m["steps"])
    assert v == pytest.approx(t["answer"], abs=1e-12)
    assert t["answer"] > m["european"] + 0.004  # early exercise genuinely matters


@pytest.mark.parametrize("t", BY_FAM["var_es"], ids=lambda t: t["id"])
def test_var_es_by_numerical_integration(t):
    p, L = t["meta"]["pd"], t["meta"]["lgd"]
    dist = sorted({0: (1 - p) ** 2, L: 2 * p * (1 - p), 2 * L: p ** 2}.items())

    def quantile(u):
        c = 0.0
        for loss, q in dist:
            c += q
            if c >= u:
                return loss
        return dist[-1][0]

    N = 200_000
    us = [0.95 + (i + 0.5) * 0.05 / N for i in range(N)]
    es = sum(quantile(u) for u in us) / N
    assert quantile(0.95) == t["answer"]["var95"]
    assert es == pytest.approx(t["answer"]["es95"], abs=1e-3)
    # the point of the task: each loan alone has 95% VaR of 0, the portfolio does not
    assert p < 0.05 and t["answer"]["var95"] > 0


@pytest.mark.parametrize("t", BY_FAM["fx_fwd"], ids=lambda t: t["id"])
def test_fx_forward_by_no_arbitrage_cashflows(t):
    m = t["meta"]
    # Borrow 1 GBP, convert to USD at spot, deposit USD; repay GBP. No-arb forward equates them.
    usd_at_maturity = m["spot"] * (1 + m["r_usd"] * m["days"] / 360)   # USD money market ACT/360
    gbp_owed = 1 + m["r_gbp"] * m["days"] / 365                          # GBP money market ACT/365
    assert usd_at_maturity / gbp_owed == pytest.approx(t["answer"], abs=1e-12)


def test_backtest_answer_keys_are_documented():
    for t in BY_FAM["bt_bias"]:
        assert set(t["answer"]) == {int(k) for k in t["meta"]["rationale"]}
        assert 0 < len(t["answer"]) < 6  # never "all" or "none": both sound and flawed statements present


def test_every_trap_is_separated_from_answer():
    from quanttrap.families import SEPARATION, _tol_value
    for t in TASKS:
        for name, v in t["traps"].items():
            if t["answer_type"] == "number":
                assert abs(v - t["answer"]) > SEPARATION * _tol_value(t["tolerance"], t["answer"]), (t["id"], name)
