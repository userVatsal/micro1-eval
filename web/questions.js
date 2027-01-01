// Made by web/build.py from tasks/tasks.jsonl. Don't edit by hand.
export default [
 {
  "id": "F01_lev_etf_01",
  "title": "The daily fund",
  "lesson": "The fund resets every day, so gains and losses build on each other.",
  "exact": "A daily-rebalanced leveraged ETF seeks to deliver -2x (inverse) the DAILY return of its equity index. Ignore fees, financing costs, and tracking error (the ETF hits its daily target exactly).\n\nThe index's daily returns over six consecutive trading days are:\n-2.6%, -3.3%, -2.3%, -2.3%, +0.9%, +4.3%\n\nWhat is the ETF's cumulative return over the six days, in percent (e.g. -1.23 for -1.23%), to 2 decimal places?",
  "intro": "Every single day, a fund moves twice as much as the market, in the opposite direction.",
  "data": [
   [
    "The market, day by day",
    "-2.6%  -3.3%  -2.3%  -2.3%  +0.9%  +4.3%"
   ]
  ],
  "ask": "What did the fund make over the six days?",
  "choices": [
   {
    "label": "10.13%",
    "value": 10.13,
    "trap": null,
    "text": null
   },
   {
    "label": "10.77%",
    "value": 10.77,
    "trap": "leverage_times_index_cumulative",
    "text": "You multiplied the market's six-day total. The fund resets every day, so each day builds on the last."
   },
   {
    "label": "10.60%",
    "value": 10.6,
    "trap": "leverage_times_sum_of_returns",
    "text": "You added up the daily moves. Returns multiply, they don't add."
   }
  ]
 },
 {
  "id": "F03_buy_hold_01",
  "title": "Buy and forget",
  "lesson": "Left alone, the winners grow into a bigger share of the pot.",
  "exact": "An investor puts money into three assets at the start of month 1 with weights Equities 45%, Bonds 35%, Gold 20%. The portfolio is NOT rebalanced (buy-and-hold) for three months. Monthly simple returns:\n\n            Month1   Month2   Month3\n  Equities    +8.3%   +12.9%    -6.8%\n  Bonds       +2.9%    +9.9%    +3.8%\n  Gold        +9.3%    -2.1%    +7.3%\n\nWhat is the portfolio's total return over the three months, in percent, to 2 decimal places?",
  "intro": "You split your money three ways, then don't touch it for three months.",
  "data": [
   [
    "Equities, 45%",
    "+8.3%  +12.9%  -6.8%"
   ],
   [
    "Bonds, 35%",
    "+2.9%  +9.9%  +3.8%"
   ],
   [
    "Gold, 20%",
    "+9.3%  -2.1%  +7.3%"
   ]
  ],
  "ask": "What did you make in total?",
  "choices": [
   {
    "label": "15.33%",
    "value": 15.33,
    "trap": null,
    "text": null
   },
   {
    "label": "15.73%",
    "value": 15.73,
    "trap": "monthly_rebalanced",
    "text": "You reset the mix every month. This investor never touched it, so winners grew into a bigger share."
   },
   {
    "label": "15.19%",
    "value": 15.19,
    "trap": "sum_of_weighted_simple_returns",
    "text": "You added the monthly returns. They need to multiply."
   }
  ]
 },
 {
  "id": "F04_corp_action_01",
  "title": "The share split",
  "lesson": "You count the extra shares from the split and the dividend put back in.",
  "exact": "You buy 100 shares of a stock at the close on Day 0 and hold to the close on Day 7. Daily closing prices (in GBP) and corporate actions:\n\n  Day 0: 131.34\n  Day 1: 134.64\n  Day 2: 138.41\n  Day 3: 69.26  <- 2-for-1 stock split effective at the open (this and later prices are post-split)\n  Day 4: 67.79  <- ex-dividend date; cash dividend of 1.19 per (post-split) share\n  Day 5: 65.83\n  Day 6: 65.78\n  Day 7: 64.01\n\nAssume the dividend is paid on the ex-dividend date and immediately reinvested in the stock (fractional shares allowed) at that day's closing price. No taxes or costs.\n\nWhat is your total return from the Day 0 close to the Day 7 close, in percent, to 2 decimal places?",
  "intro": "You buy a share and hold it for a week.",
  "data": [
   [
    "You pay",
    "£131.34"
   ],
   [
    "Day 3",
    "Each share splits into 2"
   ],
   [
    "Day 4",
    "£1.19 dividend a share, put back in at £67.79"
   ],
   [
    "Price at the end",
    "£64.01"
   ]
  ],
  "ask": "What did you really make?",
  "choices": [
   {
    "label": "-51.26%",
    "value": -51.26,
    "trap": "raw_price_return_ignores_split",
    "text": "You only compared the two prices. The split gave you more shares, so the lower price isn't a loss."
   },
   {
    "label": "-1.67%",
    "value": -1.67,
    "trap": "dividend_on_presplit_share_count",
    "text": "You counted the dividend on your old number of shares. It came after the split."
   },
   {
    "label": "-0.82%",
    "value": -0.82,
    "trap": null,
    "text": null
   },
   {
    "label": "-2.53%",
    "value": -2.53,
    "trap": "split_adjusted_ignores_dividend",
    "text": "You forgot the dividend."
   }
  ]
 },
 {
  "id": "F10_fx_fwd_01",
  "title": "Pounds to dollars",
  "lesson": "Pounds count a 365-day year and dollars a 360-day one. Small gap, real money.",
  "exact": "GBPUSD spot is 1.3365 (US dollars per 1 pound). The forward date is 273 calendar days after the spot date. Money-market deposit rates for that period (simple interest, quoted on each currency's standard money-market day-count convention) are:\n\n  GBP: 4.40% per annum\n  USD: 3.99% per annum\n\nAssuming covered interest parity holds exactly, what is the outright GBPUSD forward rate? Give 5 decimal places.",
  "intro": "You agree today to swap pounds for dollars later. Banks set the rate from the interest in each country.",
  "data": [
   [
    "£1 today",
    "$1.3365"
   ],
   [
    "Interest in pounds",
    "4.40%"
   ],
   [
    "Interest in dollars",
    "3.99%"
   ],
   [
    "Days until the swap",
    "273"
   ]
  ],
  "ask": "What rate should the bank quote?",
  "choices": [
   {
    "label": "$1.33194",
    "value": 1.33194,
    "trap": "day_counts_swapped",
    "text": "You had the day counts the wrong way round. Pounds use 365 days, dollars use 360."
   },
   {
    "label": "$1.33994",
    "value": 1.33994,
    "trap": "rates_inverted",
    "text": "You swapped the two interest rates."
   },
   {
    "label": "$1.33248",
    "value": 1.33248,
    "trap": "both_act360",
    "text": "You used a 360-day year for both. Pounds use 365."
   },
   {
    "label": "$1.33307",
    "value": 1.33307,
    "trap": null,
    "text": null
   }
  ]
 },
 {
  "id": "F08_var_es_01",
  "title": "Two loans",
  "lesson": "The worst 5% is mostly one loan failing, with a small slice of both.",
  "exact": "A bank holds two loans. Each loses GBP 400m if it defaults and nothing otherwise. Each defaults with probability 4.5% over the year, independently of the other.\n\nDefine, for confidence level alpha, Value-at-Risk VaR_alpha = inf{ l : P(Loss <= l) >= alpha } and Expected Shortfall ES_alpha = (1/(1 - alpha)) * integral from alpha to 1 of VaR_u du.\n\nCompute the 95% VaR and the 95% Expected Shortfall of the PORTFOLIO loss (in GBP m, to 2 decimal places).",
  "intro": "A bank makes two separate loans.",
  "data": [
   [
    "Chance each one fails",
    "4.5%"
   ],
   [
    "Lost if it fails",
    "£400m"
   ]
  ],
  "ask": "In the worst 5% of outcomes, how much does the bank lose on average?",
  "choices": [
   {
    "label": "£416.20m",
    "value": 416.2,
    "trap": null,
    "text": null
   },
   {
    "label": "£409.21m",
    "value": 409.21,
    "trap": "es95:conditional_tail_expectation_ge_var",
    "text": "You averaged every outcome where a loan fails. That covers more than the worst 5%."
   },
   {
    "label": "£720.00m",
    "value": 720.0,
    "trap": "es95:sum_of_standalone_es",
    "text": "You added the two loans' risks, as if they always fail together."
   },
   {
    "label": "£800.00m",
    "value": 800.0,
    "trap": "es95:expectation_strictly_above_var",
    "text": "You only counted both loans failing. That's far rarer than 5%."
   }
  ]
 },
 {
  "id": "F09_bt_bias_01",
  "title": "The flawed test",
  "lesson": "A flawed test makes a strategy look better than it is.",
  "exact": "You are reviewing a backtest of a systematic strategy ('Equity momentum') before it is presented to an investment committee. The research note describes the methodology in these statements:\n\n  1. The universe is every stock that is in the S&P 500 index today, backtested from 2005 to 2024.\n  2. The signal is 12-1 month momentum: the 12-month total return skipping the most recent month.\n  3. Signals are computed from month-end closing prices and trades are executed at the next trading day's open.\n  4. Prices come from the vendor's current split- and dividend-back-adjusted series, and stocks are excluded at each rebalance if that adjusted price is below $5.\n  5. Transaction costs of 10 bps per side are charged on traded notional.\n  6. Positions are scaled so the portfolio targets 10% volatility, using each stock's realised volatility estimated over the full 2005-2024 sample.\n\nIdentify EVERY statement that introduces a bias or flaw that makes the backtest's reported performance unreliable (typically overstated). Statements that describe sound practice should not be listed. If none are flawed, return an empty list.",
  "intro": "Someone tested a trading strategy on old data. Parts of the test are wrong, which makes the results look too good.",
  "data": [],
  "ask": "Tap every step that's a mistake.",
  "steps": [
   {
    "text": "The universe is every stock that is in the S&P 500 index today, backtested from 2005 to 2024.",
    "why": "Survivorship bias: today's constituents are firms that survived and grew; failures are excluded."
   },
   {
    "text": "The signal is 12-1 month momentum: the 12-month total return skipping the most recent month.",
    "why": null
   },
   {
    "text": "Signals are computed from month-end closing prices and trades are executed at the next trading day's open.",
    "why": null
   },
   {
    "text": "Prices come from the vendor's current split- and dividend-back-adjusted series, and stocks are excluded at each rebalance if that adjusted price is below $5.",
    "why": "Look-ahead: back-adjusted prices are rescaled by FUTURE dividends/splits, so historical price levels (and a $5 filter applied to them) use information not available at the time."
   },
   {
    "text": "Transaction costs of 10 bps per side are charged on traded notional.",
    "why": null
   },
   {
    "text": "Positions are scaled so the portfolio targets 10% volatility, using each stock's realised volatility estimated over the full 2005-2024 sample.",
    "why": "Look-ahead: full-sample volatility uses future data at every rebalance."
   }
  ]
 },
 {
  "id": "F06_gilt_ai_01",
  "title": "The bond",
  "lesson": "Who pays depends on the cut-off date, and the days are counted exactly.",
  "exact": "A (hypothetical) UK conventional gilt, the 3 3/4% Treasury Gilt 2035, pays its coupon semi-annually on March 7 and September 7. The coupon dates are not affected by weekends.\n\nYou buy GBP 100,000 nominal for settlement on 25 February 2027 (Thursday). The previous coupon was paid on 7 September 2026 (Monday); the next coupon is due on 7 March 2027 (Sunday), and the gilt's ex-dividend date for that coupon is 25 February 2027 (Thursday).\n\nUsing the UK Debt Management Office's accrued-interest convention for conventional gilts, compute the accrued interest on this trade in GBP, to the nearest penny. Report it as a signed amount from the buyer's perspective: positive means the buyer pays accrued interest to the seller; negative means the seller pays it to the buyer.",
  "intro": "You buy £100,000 of a UK government bond between two interest payments.",
  "data": [
   [
    "Interest",
    "3.75% a year, in two halves"
   ],
   [
    "Last payment",
    "7 Sep 2026"
   ],
   [
    "You buy on",
    "25 Feb 2027"
   ],
   [
    "Cut-off date",
    "25 Feb 2027. Buy on or after it and the seller keeps the next payment"
   ],
   [
    "Next payment",
    "7 Mar 2027"
   ]
  ],
  "ask": "Who pays whom for the interest so far?",
  "choices": [
   {
    "label": "Seller pays you £102.74",
    "value": -102.74,
    "trap": "act365_fixed_basis",
    "text": "You counted days out of 365. UK government bonds use the real number of days between payments."
   },
   {
    "label": "You pay £1,771.41",
    "value": 1771.41,
    "trap": "wrong_cum_ex_branch",
    "text": "You mixed up who gets the next payment. It depends on whether you bought before the cut-off date."
   },
   {
    "label": "You pay £103.59",
    "value": 103.59,
    "trap": "magnitude_without_sign",
    "text": "Right amount, wrong person paying."
   },
   {
    "label": "Seller pays you £103.59",
    "value": -103.59,
    "trap": null,
    "text": null
   }
  ]
 },
 {
  "id": "F05_kelly_01",
  "title": "The bet size",
  "lesson": "Growth is the average return minus a charge for the swings.",
  "exact": "A risky asset follows geometric Brownian motion with instantaneous expected (arithmetic) return mu = 7.7% per year and volatility sigma = 15% per year. Cash earns a continuously compounded risk-free rate of 2.3% per year, and the investor can borrow at the same rate.\n\nThe investor continuously rebalances to hold a constant fraction of wealth in the risky asset equal to 1.5 times the Kelly-optimal (growth-optimal) fraction.\n\nWhat is the expected continuously compounded (logarithmic) growth rate of the investor's wealth, in percent per year, to 2 decimal places?",
  "intro": "There's a perfect bet size for growing money, called Kelly. You bet 1.5 times that, borrowing if you need to.",
  "data": [
   [
    "Average return",
    "7.7% a year"
   ],
   [
    "Swings (volatility)",
    "15% a year"
   ],
   [
    "Cash pays, loans cost",
    "2.3% a year"
   ]
  ],
  "ask": "How fast does your money grow each year?",
  "choices": [
   {
    "label": "0.38%",
    "value": 0.38,
    "trap": "kelly_fraction_ignores_rf",
    "text": "You sized the bet without taking off what cash pays."
   },
   {
    "label": "7.16%",
    "value": 7.16,
    "trap": null,
    "text": null
   },
   {
    "label": "21.74%",
    "value": 21.74,
    "trap": "no_variance_drag",
    "text": "You forgot that big swings eat into growth. Losing 50% needs a 100% gain to recover."
   },
   {
    "label": "-7.42%",
    "value": -7.42,
    "trap": "variance_drag_without_half",
    "text": "You took off twice as much as you should for the swings."
   }
  ]
 },
 {
  "id": "F07_am_put_01",
  "title": "The early exit",
  "lesson": "Being able to use it early adds value, and the price tree counts that.",
  "exact": "Price an AMERICAN put option with S0 = 108, strike K = 116, time to expiry T = 1.5 years, volatility sigma = 24%, continuously compounded risk-free rate r = 6.7%, no dividends.\n\nUse a 3-step Cox-Ross-Rubinstein binomial tree: dt = T/3, u = exp(sigma*sqrt(dt)), d = 1/u, risk-neutral probability p = (exp(r*dt) - d)/(u - d), and discount each step by exp(-r*dt).\n\nGive the option value to 4 decimal places.",
  "intro": "You hold the right to sell a share for 116 on any day in the next 1.5 years.",
  "data": [
   [
    "Share price now",
    "108"
   ],
   [
    "Swings (volatility)",
    "24% a year"
   ],
   [
    "Interest rate",
    "6.7%"
   ]
  ],
  "ask": "What is that right worth, using a three-step price tree?",
  "choices": [
   {
    "label": "11.3623",
    "value": 11.3623,
    "trap": "european_value_no_early_exercise",
    "text": "You assumed it can only be used on the last day. Being able to use it early makes it worth more."
   },
   {
    "label": "8.0000",
    "value": 8,
    "trap": "intrinsic_value_today",
    "text": "That's what you'd get by using it right now. The chance to wait is worth something too."
   },
   {
    "label": "13.0890",
    "value": 13.089,
    "trap": null,
    "text": null
   }
  ]
 },
 {
  "id": "F02_sharpe_ac_01",
  "title": "Months that follow",
  "lesson": "Months that follow each other make the yearly risk bigger than the usual shortcut says.",
  "exact": "A hedge fund's monthly excess returns (over cash) have a mean of 0.60% and a standard deviation of 2.6%. The returns are positively serially correlated: they follow a stationary AR(1) process with first-order autocorrelation rho = 0.35 (a common pattern for funds holding illiquid, mark-to-model assets).\n\nTreat the annual excess return as the sum of the 12 monthly excess returns. What is the Sharpe ratio of the ANNUAL excess return (annual mean divided by annual standard deviation)? Give the answer to 3 decimal places.",
  "intro": "A fund's months follow each other: a good one is often followed by another.",
  "data": [
   [
    "Average month, above cash",
    "0.60%"
   ],
   [
    "Typical monthly swing",
    "2.6%"
   ],
   [
    "Link between months (autocorrelation)",
    "0.35"
   ]
  ],
  "ask": "What is its yearly Sharpe ratio, the return for each unit of risk?",
  "choices": [
   {
    "label": "0.799",
    "value": 0.799,
    "trap": "sqrt12_scaling",
    "text": "You scaled up with the usual square root of 12. That only works when one month tells you nothing about the next."
   },
   {
    "label": "1.116",
    "value": 1.116,
    "trap": "sign_flipped_autocorrelation",
    "text": "You assumed good months are followed by bad ones. Here it's the other way round."
   },
   {
    "label": "0.574",
    "value": 0.574,
    "trap": null,
    "text": null
   },
   {
    "label": "0.555",
    "value": 0.555,
    "trap": "asymptotic_formula_not_q12",
    "text": "You used a shortcut meant for very long periods, not 12 months."
   }
  ]
 },
 {
  "id": "F01_lev_etf_02",
  "title": "The daily fund",
  "lesson": "The fund resets every day, so gains and losses build on each other.",
  "exact": "A daily-rebalanced leveraged ETF seeks to deliver 2x the DAILY return of its equity index. Ignore fees, financing costs, and tracking error (the ETF hits its daily target exactly).\n\nThe index's daily returns over six consecutive trading days are:\n-1.1%, +4.0%, -1.0%, +1.8%, +1.2%, -0.4%\n\nWhat is the ETF's cumulative return over the six days, in percent (e.g. -1.23 for -1.23%), to 2 decimal places?",
  "intro": "Every single day, a fund moves twice as much as the market.",
  "data": [
   [
    "The market, day by day",
    "-1.1%  +4.0%  -1.0%  +1.8%  +1.2%  -0.4%"
   ]
  ],
  "ask": "What did the fund make over the six days?",
  "choices": [
   {
    "label": "8.97%",
    "value": 8.97,
    "trap": "leverage_times_index_cumulative",
    "text": "You multiplied the market's six-day total. The fund resets every day, so each day builds on the last."
   },
   {
    "label": "9.00%",
    "value": 9.0,
    "trap": "leverage_times_sum_of_returns",
    "text": "You added up the daily moves. Returns multiply, they don't add."
   },
   {
    "label": "8.93%",
    "value": 8.93,
    "trap": null,
    "text": null
   }
  ]
 },
 {
  "id": "F03_buy_hold_02",
  "title": "Buy and forget",
  "lesson": "Left alone, the winners grow into a bigger share of the pot.",
  "exact": "An investor puts money into three assets at the start of month 1 with weights Equities 40%, Bonds 40%, Gold 20%. The portfolio is NOT rebalanced (buy-and-hold) for three months. Monthly simple returns:\n\n            Month1   Month2   Month3\n  Equities    -1.7%   +12.8%   +14.3%\n  Bonds       -0.6%    +4.4%   +13.4%\n  Gold        +6.5%    -3.1%    +7.0%\n\nWhat is the portfolio's total return over the three months, in percent, to 2 decimal places?",
  "intro": "You split your money three ways, then don't touch it for three months.",
  "data": [
   [
    "Equities, 40%",
    "-1.7%  +12.8%  +14.3%"
   ],
   [
    "Bonds, 40%",
    "-0.6%  +4.4%  +13.4%"
   ],
   [
    "Gold, 20%",
    "+6.5%  -3.1%  +7.0%"
   ]
  ],
  "ask": "What did you make in total?",
  "choices": [
   {
    "label": "19.12%",
    "value": 19.12,
    "trap": "sum_of_weighted_simple_returns",
    "text": "You added the monthly returns. They need to multiply."
   },
   {
    "label": "19.85%",
    "value": 19.85,
    "trap": null,
    "text": null
   },
   {
    "label": "19.98%",
    "value": 19.98,
    "trap": "monthly_rebalanced",
    "text": "You reset the mix every month. This investor never touched it, so winners grew into a bigger share."
   }
  ]
 },
 {
  "id": "F04_corp_action_02",
  "title": "The share split",
  "lesson": "You count the extra shares from the split and the dividend put back in.",
  "exact": "You buy 100 shares of a stock at the close on Day 0 and hold to the close on Day 7. Daily closing prices (in GBP) and corporate actions:\n\n  Day 0: 174.95\n  Day 1: 180.25\n  Day 2: 175.02\n  Day 3: 60.33  <- 3-for-1 stock split effective at the open (this and later prices are post-split)\n  Day 4: 60.01  <- ex-dividend date; cash dividend of 1.11 per (post-split) share\n  Day 5: 61.45\n  Day 6: 60.32\n  Day 7: 62.26\n\nAssume the dividend is paid on the ex-dividend date and immediately reinvested in the stock (fractional shares allowed) at that day's closing price. No taxes or costs.\n\nWhat is your total return from the Day 0 close to the Day 7 close, in percent, to 2 decimal places?",
  "intro": "You buy a share and hold it for a week.",
  "data": [
   [
    "You pay",
    "£174.95"
   ],
   [
    "Day 3",
    "Each share splits into 3"
   ],
   [
    "Day 4",
    "£1.11 dividend a share, put back in at £60.01"
   ],
   [
    "Price at the end",
    "£62.26"
   ]
  ],
  "ask": "What did you really make?",
  "choices": [
   {
    "label": "7.42%",
    "value": 7.42,
    "trap": "dividend_on_presplit_share_count",
    "text": "You counted the dividend on your old number of shares. It came after the split."
   },
   {
    "label": "6.76%",
    "value": 6.76,
    "trap": "split_adjusted_ignores_dividend",
    "text": "You forgot the dividend."
   },
   {
    "label": "-64.41%",
    "value": -64.41,
    "trap": "raw_price_return_ignores_split",
    "text": "You only compared the two prices. The split gave you more shares, so the lower price isn't a loss."
   },
   {
    "label": "8.74%",
    "value": 8.74,
    "trap": null,
    "text": null
   }
  ]
 },
 {
  "id": "F10_fx_fwd_02",
  "title": "Pounds to dollars",
  "lesson": "Pounds count a 365-day year and dollars a 360-day one. Small gap, real money.",
  "exact": "GBPUSD spot is 1.2768 (US dollars per 1 pound). The forward date is 182 calendar days after the spot date. Money-market deposit rates for that period (simple interest, quoted on each currency's standard money-market day-count convention) are:\n\n  GBP: 3.72% per annum\n  USD: 4.82% per annum\n\nAssuming covered interest parity holds exactly, what is the outright GBPUSD forward rate? Give 5 decimal places.",
  "intro": "You agree today to swap pounds for dollars later. Banks set the rate from the interest in each country.",
  "data": [
   [
    "£1 today",
    "$1.2768"
   ],
   [
    "Interest in pounds",
    "3.72%"
   ],
   [
    "Interest in dollars",
    "4.82%"
   ],
   [
    "Days until the swap",
    "182"
   ]
  ],
  "ask": "What rate should the bank quote?",
  "choices": [
   {
    "label": "$1.28377",
    "value": 1.28377,
    "trap": "both_act360",
    "text": "You used a 360-day year for both. Pounds use 365."
   },
   {
    "label": "$1.26955",
    "value": 1.26955,
    "trap": "rates_inverted",
    "text": "You swapped the two interest rates."
   },
   {
    "label": "$1.28335",
    "value": 1.28335,
    "trap": "day_counts_swapped",
    "text": "You had the day counts the wrong way round. Pounds use 365 days, dollars use 360."
   },
   {
    "label": "$1.28409",
    "value": 1.28409,
    "trap": null,
    "text": null
   }
  ]
 },
 {
  "id": "F08_var_es_02",
  "title": "Two loans",
  "lesson": "The worst 5% is mostly one loan failing, with a small slice of both.",
  "exact": "A bank holds two loans. Each loses GBP 400m if it defaults and nothing otherwise. Each defaults with probability 3.0% over the year, independently of the other.\n\nDefine, for confidence level alpha, Value-at-Risk VaR_alpha = inf{ l : P(Loss <= l) >= alpha } and Expected Shortfall ES_alpha = (1/(1 - alpha)) * integral from alpha to 1 of VaR_u du.\n\nCompute the 95% VaR and the 95% Expected Shortfall of the PORTFOLIO loss (in GBP m, to 2 decimal places).",
  "intro": "A bank makes two separate loans.",
  "data": [
   [
    "Chance each one fails",
    "3.0%"
   ],
   [
    "Lost if it fails",
    "£400m"
   ]
  ],
  "ask": "In the worst 5% of outcomes, how much does the bank lose on average?",
  "choices": [
   {
    "label": "£800.00m",
    "value": 800.0,
    "trap": "es95:expectation_strictly_above_var",
    "text": "You only counted both loans failing. That's far rarer than 5%."
   },
   {
    "label": "£406.09m",
    "value": 406.09,
    "trap": "es95:conditional_tail_expectation_ge_var",
    "text": "You averaged every outcome where a loan fails. That covers more than the worst 5%."
   },
   {
    "label": "£480.00m",
    "value": 480.0,
    "trap": "es95:sum_of_standalone_es",
    "text": "You added the two loans' risks, as if they always fail together."
   },
   {
    "label": "£407.20m",
    "value": 407.2,
    "trap": null,
    "text": null
   }
  ]
 },
 {
  "id": "F09_bt_bias_02",
  "title": "The flawed test",
  "lesson": "A flawed test makes a strategy look better than it is.",
  "exact": "You are reviewing a backtest of a systematic strategy ('Value factor with fundamentals') before it is presented to an investment committee. The research note describes the methodology in these statements:\n\n  1. Book value is taken from each company's quarterly report and aligned to the fiscal quarter-end date it refers to.\n  2. The universe comes from a point-in-time constituent database that includes delisted stocks and their delisting returns.\n  3. Market capitalisation uses shares outstanding as of each rebalance date from the same point-in-time database.\n  4. The researcher tried 200 combinations of value metric, holding period and weighting scheme, and reports the in-sample Sharpe ratio of the best one as the expected live Sharpe.\n  5. The portfolio rebalances monthly and trades at the next day's VWAP.\n  6. The short leg is charged historical borrow fees from a securities-lending dataset, and stocks flagged hard-to-borrow on the rebalance date are excluded.\n\nIdentify EVERY statement that introduces a bias or flaw that makes the backtest's reported performance unreliable (typically overstated). Statements that describe sound practice should not be listed. If none are flawed, return an empty list.",
  "intro": "Someone tested a trading strategy on old data. Parts of the test are wrong, which makes the results look too good.",
  "data": [],
  "ask": "Tap every step that's a mistake.",
  "steps": [
   {
    "text": "Book value is taken from each company's quarterly report and aligned to the fiscal quarter-end date it refers to.",
    "why": "Look-ahead: reports are filed weeks after quarter-end; data must be aligned to the filing/availability date."
   },
   {
    "text": "The universe comes from a point-in-time constituent database that includes delisted stocks and their delisting returns.",
    "why": null
   },
   {
    "text": "Market capitalisation uses shares outstanding as of each rebalance date from the same point-in-time database.",
    "why": null
   },
   {
    "text": "The researcher tried 200 combinations of value metric, holding period and weighting scheme, and reports the in-sample Sharpe ratio of the best one as the expected live Sharpe.",
    "why": "Data snooping / selection bias: best-of-200 in-sample Sharpe is an upward-biased estimate of live performance."
   },
   {
    "text": "The portfolio rebalances monthly and trades at the next day's VWAP.",
    "why": null
   },
   {
    "text": "The short leg is charged historical borrow fees from a securities-lending dataset, and stocks flagged hard-to-borrow on the rebalance date are excluded.",
    "why": null
   }
  ]
 },
 {
  "id": "F06_gilt_ai_02",
  "title": "The bond",
  "lesson": "Who pays depends on the cut-off date, and the days are counted exactly.",
  "exact": "A (hypothetical) UK conventional gilt, the 1 1/4% Treasury Gilt 2035, pays its coupon semi-annually on March 7 and September 7. The coupon dates are not affected by weekends.\n\nYou buy GBP 100,000 nominal for settlement on 24 August 2027 (Tuesday). The previous coupon was paid on 7 March 2027 (Sunday); the next coupon is due on 7 September 2027 (Tuesday), and the gilt's ex-dividend date for that coupon is 27 August 2027 (Friday).\n\nUsing the UK Debt Management Office's accrued-interest convention for conventional gilts, compute the accrued interest on this trade in GBP, to the nearest penny. Report it as a signed amount from the buyer's perspective: positive means the buyer pays accrued interest to the seller; negative means the seller pays it to the buyer.",
  "intro": "You buy £100,000 of a UK government bond between two interest payments.",
  "data": [
   [
    "Interest",
    "1.25% a year, in two halves"
   ],
   [
    "Last payment",
    "7 Mar 2027"
   ],
   [
    "You buy on",
    "24 Aug 2027"
   ],
   [
    "Cut-off date",
    "27 Aug 2027. Buy on or after it and the seller keeps the next payment"
   ],
   [
    "Next payment",
    "7 Sep 2027"
   ]
  ],
  "ask": "Who pays whom for the interest so far?",
  "choices": [
   {
    "label": "You pay £577.45",
    "value": 577.45,
    "trap": null,
    "text": null
   },
   {
    "label": "You pay £582.19",
    "value": 582.19,
    "trap": "act365_fixed_basis",
    "text": "You counted days out of 365. UK government bonds use the real number of days between payments."
   },
   {
    "label": "Seller pays you £577.45",
    "value": -577.45,
    "trap": "magnitude_without_sign",
    "text": "Right amount, wrong person paying."
   },
   {
    "label": "Seller pays you £47.55",
    "value": -47.55,
    "trap": "wrong_cum_ex_branch",
    "text": "You mixed up who gets the next payment. It depends on whether you bought before the cut-off date."
   }
  ]
 },
 {
  "id": "F05_kelly_02",
  "title": "The bet size",
  "lesson": "Growth is the average return minus a charge for the swings.",
  "exact": "A risky asset follows geometric Brownian motion with instantaneous expected (arithmetic) return mu = 12.0% per year and volatility sigma = 17% per year. Cash earns a continuously compounded risk-free rate of 3.8% per year, and the investor can borrow at the same rate.\n\nThe investor continuously rebalances to hold a constant fraction of wealth in the risky asset equal to 0.5 times the Kelly-optimal (growth-optimal) fraction.\n\nWhat is the expected continuously compounded (logarithmic) growth rate of the investor's wealth, in percent per year, to 2 decimal places?",
  "intro": "There's a perfect bet size for growing money, called Kelly. You bet 0.5 times that, borrowing if you need to.",
  "data": [
   [
    "Average return",
    "12.0% a year"
   ],
   [
    "Swings (volatility)",
    "17% a year"
   ],
   [
    "Cash pays, loans cost",
    "3.8% a year"
   ]
  ],
  "ask": "How fast does your money grow each year?",
  "choices": [
   {
    "label": "12.52%",
    "value": 12.52,
    "trap": null,
    "text": null
   },
   {
    "label": "15.43%",
    "value": 15.43,
    "trap": "no_variance_drag",
    "text": "You forgot that big swings eat into growth. Losing 50% needs a 100% gain to recover."
   },
   {
    "label": "9.62%",
    "value": 9.62,
    "trap": "variance_drag_without_half",
    "text": "You took off twice as much as you should for the swings."
   },
   {
    "label": "14.60%",
    "value": 14.6,
    "trap": "kelly_fraction_ignores_rf",
    "text": "You sized the bet without taking off what cash pays."
   }
  ]
 },
 {
  "id": "F07_am_put_02",
  "title": "The early exit",
  "lesson": "Being able to use it early adds value, and the price tree counts that.",
  "exact": "Price an AMERICAN put option with S0 = 94, strike K = 100, time to expiry T = 0.75 years, volatility sigma = 31%, continuously compounded risk-free rate r = 7.8%, no dividends.\n\nUse a 3-step Cox-Ross-Rubinstein binomial tree: dt = T/3, u = exp(sigma*sqrt(dt)), d = 1/u, risk-neutral probability p = (exp(r*dt) - d)/(u - d), and discount each step by exp(-r*dt).\n\nGive the option value to 4 decimal places.",
  "intro": "You hold the right to sell a share for 100 on any day in the next 0.75 years.",
  "data": [
   [
    "Share price now",
    "94"
   ],
   [
    "Swings (volatility)",
    "31% a year"
   ],
   [
    "Interest rate",
    "7.8%"
   ]
  ],
  "ask": "What is that right worth, using a three-step price tree?",
  "choices": [
   {
    "label": "6.0000",
    "value": 6,
    "trap": "intrinsic_value_today",
    "text": "That's what you'd get by using it right now. The chance to wait is worth something too."
   },
   {
    "label": "10.6913",
    "value": 10.6913,
    "trap": "european_value_no_early_exercise",
    "text": "You assumed it can only be used on the last day. Being able to use it early makes it worth more."
   },
   {
    "label": "11.2703",
    "value": 11.2703,
    "trap": null,
    "text": null
   }
  ]
 },
 {
  "id": "F02_sharpe_ac_02",
  "title": "Months that follow",
  "lesson": "Months that follow each other make the yearly risk bigger than the usual shortcut says.",
  "exact": "A hedge fund's monthly excess returns (over cash) have a mean of 1.16% and a standard deviation of 5.0%. The returns are positively serially correlated: they follow a stationary AR(1) process with first-order autocorrelation rho = 0.50 (a common pattern for funds holding illiquid, mark-to-model assets).\n\nTreat the annual excess return as the sum of the 12 monthly excess returns. What is the Sharpe ratio of the ANNUAL excess return (annual mean divided by annual standard deviation)? Give the answer to 3 decimal places.",
  "intro": "A fund's months follow each other: a good one is often followed by another.",
  "data": [
   [
    "Average month, above cash",
    "1.16%"
   ],
   [
    "Typical monthly swing",
    "5.0%"
   ],
   [
    "Link between months (autocorrelation)",
    "0.50"
   ]
  ],
  "ask": "What is its yearly Sharpe ratio, the return for each unit of risk?",
  "choices": [
   {
    "label": "1.321",
    "value": 1.321,
    "trap": "sign_flipped_autocorrelation",
    "text": "You assumed good months are followed by bad ones. Here it's the other way round."
   },
   {
    "label": "0.492",
    "value": 0.492,
    "trap": null,
    "text": null
   },
   {
    "label": "0.804",
    "value": 0.804,
    "trap": "sqrt12_scaling",
    "text": "You scaled up with the usual square root of 12. That only works when one month tells you nothing about the next."
   },
   {
    "label": "0.464",
    "value": 0.464,
    "trap": "asymptotic_formula_not_q12",
    "text": "You used a shortcut meant for very long periods, not 12 months."
   }
  ]
 },
 {
  "id": "F01_lev_etf_03",
  "title": "The daily fund",
  "lesson": "The fund resets every day, so gains and losses build on each other.",
  "exact": "A daily-rebalanced leveraged ETF seeks to deliver -2x (inverse) the DAILY return of its equity index. Ignore fees, financing costs, and tracking error (the ETF hits its daily target exactly).\n\nThe index's daily returns over six consecutive trading days are:\n+3.6%, +1.1%, -4.4%, -3.5%, +1.5%, +1.4%\n\nWhat is the ETF's cumulative return over the six days, in percent (e.g. -1.23 for -1.23%), to 2 decimal places?",
  "intro": "Every single day, a fund moves twice as much as the market, in the opposite direction.",
  "data": [
   [
    "The market, day by day",
    "+3.6%  +1.1%  -4.4%  -3.5%  +1.5%  +1.4%"
   ]
  ],
  "ask": "What did the fund make over the six days?",
  "choices": [
   {
    "label": "1.10%",
    "value": 1.1,
    "trap": "leverage_times_index_cumulative",
    "text": "You multiplied the market's six-day total. The fund resets every day, so each day builds on the last."
   },
   {
    "label": "-0.38%",
    "value": -0.38,
    "trap": null,
    "text": null
   },
   {
    "label": "0.60%",
    "value": 0.6,
    "trap": "leverage_times_sum_of_returns",
    "text": "You added up the daily moves. Returns multiply, they don't add."
   }
  ]
 },
 {
  "id": "F03_buy_hold_03",
  "title": "Buy and forget",
  "lesson": "Left alone, the winners grow into a bigger share of the pot.",
  "exact": "An investor puts money into three assets at the start of month 1 with weights Equities 50%, Bonds 30%, Gold 20%. The portfolio is NOT rebalanced (buy-and-hold) for three months. Monthly simple returns:\n\n            Month1   Month2   Month3\n  Equities    +8.8%    +5.0%    -9.9%\n  Bonds       +0.2%    -9.3%    -3.4%\n  Gold       +12.2%    -9.3%    -5.1%\n\nWhat is the portfolio's total return over the three months, in percent, to 2 decimal places?",
  "intro": "You split your money three ways, then don't touch it for three months.",
  "data": [
   [
    "Equities, 50%",
    "+8.8%  +5.0%  -9.9%"
   ],
   [
    "Bonds, 30%",
    "+0.2%  -9.3%  -3.4%"
   ],
   [
    "Gold, 20%",
    "+12.2%  -9.3%  -5.1%"
   ]
  ],
  "ask": "What did you make in total?",
  "choices": [
   {
    "label": "-2.24%",
    "value": -2.24,
    "trap": "sum_of_weighted_simple_returns",
    "text": "You added the monthly returns. They need to multiply."
   },
   {
    "label": "-2.88%",
    "value": -2.88,
    "trap": null,
    "text": null
   },
   {
    "label": "-2.71%",
    "value": -2.71,
    "trap": "monthly_rebalanced",
    "text": "You reset the mix every month. This investor never touched it, so winners grew into a bigger share."
   }
  ]
 },
 {
  "id": "F04_corp_action_03",
  "title": "The share split",
  "lesson": "You count the extra shares from the split and the dividend put back in.",
  "exact": "You buy 100 shares of a stock at the close on Day 0 and hold to the close on Day 7. Daily closing prices (in GBP) and corporate actions:\n\n  Day 0: 165.13\n  Day 1: 170.37\n  Day 2: 55.19  <- 3-for-1 stock split effective at the open (this and later prices are post-split)\n  Day 3: 56.74\n  Day 4: 55.54  <- ex-dividend date; cash dividend of 1.02 per (post-split) share\n  Day 5: 55.97\n  Day 6: 57.56\n  Day 7: 57.91\n\nAssume the dividend is paid on the ex-dividend date and immediately reinvested in the stock (fractional shares allowed) at that day's closing price. No taxes or costs.\n\nWhat is your total return from the Day 0 close to the Day 7 close, in percent, to 2 decimal places?",
  "intro": "You buy a share and hold it for a week.",
  "data": [
   [
    "You pay",
    "£165.13"
   ],
   [
    "Day 2",
    "Each share splits into 3"
   ],
   [
    "Day 4",
    "£1.02 dividend a share, put back in at £55.54"
   ],
   [
    "Price at the end",
    "£57.91"
   ]
  ],
  "ask": "What did you really make?",
  "choices": [
   {
    "label": "5.85%",
    "value": 5.85,
    "trap": "dividend_on_presplit_share_count",
    "text": "You counted the dividend on your old number of shares. It came after the split."
   },
   {
    "label": "7.14%",
    "value": 7.14,
    "trap": null,
    "text": null
   },
   {
    "label": "-64.93%",
    "value": -64.93,
    "trap": "raw_price_return_ignores_split",
    "text": "You only compared the two prices. The split gave you more shares, so the lower price isn't a loss."
   },
   {
    "label": "5.21%",
    "value": 5.21,
    "trap": "split_adjusted_ignores_dividend",
    "text": "You forgot the dividend."
   }
  ]
 },
 {
  "id": "F10_fx_fwd_03",
  "title": "Pounds to dollars",
  "lesson": "Pounds count a 365-day year and dollars a 360-day one. Small gap, real money.",
  "exact": "GBPUSD spot is 1.3092 (US dollars per 1 pound). The forward date is 273 calendar days after the spot date. Money-market deposit rates for that period (simple interest, quoted on each currency's standard money-market day-count convention) are:\n\n  GBP: 4.75% per annum\n  USD: 5.37% per annum\n\nAssuming covered interest parity holds exactly, what is the outright GBPUSD forward rate? Give 5 decimal places.",
  "intro": "You agree today to swap pounds for dollars later. Banks set the rate from the interest in each country.",
  "data": [
   [
    "£1 today",
    "$1.3092"
   ],
   [
    "Interest in pounds",
    "4.75%"
   ],
   [
    "Interest in dollars",
    "5.37%"
   ],
   [
    "Days until the swap",
    "273"
   ]
  ],
  "ask": "What rate should the bank quote?",
  "choices": [
   {
    "label": "$1.31514",
    "value": 1.31514,
    "trap": "both_act360",
    "text": "You used a 360-day year for both. Pounds use 365."
   },
   {
    "label": "$1.31577",
    "value": 1.31577,
    "trap": null,
    "text": null
   },
   {
    "label": "$1.31444",
    "value": 1.31444,
    "trap": "day_counts_swapped",
    "text": "You had the day counts the wrong way round. Pounds use 365 days, dollars use 360."
   },
   {
    "label": "$1.30266",
    "value": 1.30266,
    "trap": "rates_inverted",
    "text": "You swapped the two interest rates."
   }
  ]
 },
 {
  "id": "F08_var_es_03",
  "title": "Two loans",
  "lesson": "The worst 5% is mostly one loan failing, with a small slice of both.",
  "exact": "A bank holds two loans. Each loses GBP 100m if it defaults and nothing otherwise. Each defaults with probability 4.5% over the year, independently of the other.\n\nDefine, for confidence level alpha, Value-at-Risk VaR_alpha = inf{ l : P(Loss <= l) >= alpha } and Expected Shortfall ES_alpha = (1/(1 - alpha)) * integral from alpha to 1 of VaR_u du.\n\nCompute the 95% VaR and the 95% Expected Shortfall of the PORTFOLIO loss (in GBP m, to 2 decimal places).",
  "intro": "A bank makes two separate loans.",
  "data": [
   [
    "Chance each one fails",
    "4.5%"
   ],
   [
    "Lost if it fails",
    "£100m"
   ]
  ],
  "ask": "In the worst 5% of outcomes, how much does the bank lose on average?",
  "choices": [
   {
    "label": "£200.00m",
    "value": 200.0,
    "trap": "es95:expectation_strictly_above_var",
    "text": "You only counted both loans failing. That's far rarer than 5%."
   },
   {
    "label": "£102.30m",
    "value": 102.3,
    "trap": "es95:conditional_tail_expectation_ge_var",
    "text": "You averaged every outcome where a loan fails. That covers more than the worst 5%."
   },
   {
    "label": "£104.05m",
    "value": 104.05,
    "trap": null,
    "text": null
   },
   {
    "label": "£180.00m",
    "value": 180.0,
    "trap": "es95:sum_of_standalone_es",
    "text": "You added the two loans' risks, as if they always fail together."
   }
  ]
 },
 {
  "id": "F09_bt_bias_03",
  "title": "The flawed test",
  "lesson": "A flawed test makes a strategy look better than it is.",
  "exact": "You are reviewing a backtest of a systematic strategy ('Intraday futures trend') before it is presented to an investment committee. The research note describes the methodology in these statements:\n\n  1. A continuous futures series is built by switching to the next contract on each expiry date, without back-adjustment, and strategy returns are computed from changes in this stitched price series.\n  2. On hourly bars, the signal for bar t uses bar t's closing price and the trade is assumed filled at that same closing price.\n  3. Exchange timestamps are converted to UTC, accounting for daylight-saving changes.\n  4. Each trade pays exchange commission plus half the prevailing bid-ask spread.\n  5. The 2023-2024 holdout period was evaluated once, after the model was frozen.\n  6. Macro announcement surprises are computed from the vendor's current (latest revised) data series, joined at each announcement's scheduled release time.\n\nIdentify EVERY statement that introduces a bias or flaw that makes the backtest's reported performance unreliable (typically overstated). Statements that describe sound practice should not be listed. If none are flawed, return an empty list.",
  "intro": "Someone tested a trading strategy on old data. Parts of the test are wrong, which makes the results look too good.",
  "data": [],
  "ask": "Tap every step that's a mistake.",
  "steps": [
   {
    "text": "A continuous futures series is built by switching to the next contract on each expiry date, without back-adjustment, and strategy returns are computed from changes in this stitched price series.",
    "why": "Roll gaps between contracts appear as fake returns in an unadjusted stitched series."
   },
   {
    "text": "On hourly bars, the signal for bar t uses bar t's closing price and the trade is assumed filled at that same closing price.",
    "why": "Look-ahead / unachievable fill: you cannot observe a bar's close and also trade at it."
   },
   {
    "text": "Exchange timestamps are converted to UTC, accounting for daylight-saving changes.",
    "why": null
   },
   {
    "text": "Each trade pays exchange commission plus half the prevailing bid-ask spread.",
    "why": null
   },
   {
    "text": "The 2023-2024 holdout period was evaluated once, after the model was frozen.",
    "why": null
   },
   {
    "text": "Macro announcement surprises are computed from the vendor's current (latest revised) data series, joined at each announcement's scheduled release time.",
    "why": "Look-ahead: revised figures were not known at release time; first-release (vintage) data are required."
   }
  ]
 },
 {
  "id": "F06_gilt_ai_03",
  "title": "The bond",
  "lesson": "Who pays depends on the cut-off date, and the days are counted exactly.",
  "exact": "A (hypothetical) UK conventional gilt, the 7/8% Treasury Gilt 2035, pays its coupon semi-annually on June 7 and December 7. The coupon dates are not affected by weekends.\n\nYou buy GBP 100,000 nominal for settlement on 28 May 2027 (Friday). The previous coupon was paid on 7 December 2026 (Monday); the next coupon is due on 7 June 2027 (Monday), and the gilt's ex-dividend date for that coupon is 27 May 2027 (Thursday).\n\nUsing the UK Debt Management Office's accrued-interest convention for conventional gilts, compute the accrued interest on this trade in GBP, to the nearest penny. Report it as a signed amount from the buyer's perspective: positive means the buyer pays accrued interest to the seller; negative means the seller pays it to the buyer.",
  "intro": "You buy £100,000 of a UK government bond between two interest payments.",
  "data": [
   [
    "Interest",
    "0.875% a year, in two halves"
   ],
   [
    "Last payment",
    "7 Dec 2026"
   ],
   [
    "You buy on",
    "28 May 2027"
   ],
   [
    "Cut-off date",
    "27 May 2027. Buy on or after it and the seller keeps the next payment"
   ],
   [
    "Next payment",
    "7 Jun 2027"
   ]
  ],
  "ask": "Who pays whom for the interest so far?",
  "choices": [
   {
    "label": "You pay £413.46",
    "value": 413.46,
    "trap": "wrong_cum_ex_branch",
    "text": "You mixed up who gets the next payment. It depends on whether you bought before the cut-off date."
   },
   {
    "label": "Seller pays you £23.97",
    "value": -23.97,
    "trap": "act365_fixed_basis",
    "text": "You counted days out of 365. UK government bonds use the real number of days between payments."
   },
   {
    "label": "You pay £24.04",
    "value": 24.04,
    "trap": "magnitude_without_sign",
    "text": "Right amount, wrong person paying."
   },
   {
    "label": "Seller pays you £24.04",
    "value": -24.04,
    "trap": null,
    "text": null
   }
  ]
 },
 {
  "id": "F05_kelly_03",
  "title": "The bet size",
  "lesson": "Growth is the average return minus a charge for the swings.",
  "exact": "A risky asset follows geometric Brownian motion with instantaneous expected (arithmetic) return mu = 11.9% per year and volatility sigma = 23% per year. Cash earns a continuously compounded risk-free rate of 3.0% per year, and the investor can borrow at the same rate.\n\nThe investor continuously rebalances to hold a constant fraction of wealth in the risky asset equal to 2.5 times the Kelly-optimal (growth-optimal) fraction.\n\nWhat is the expected continuously compounded (logarithmic) growth rate of the investor's wealth, in percent per year, to 2 decimal places?",
  "intro": "There's a perfect bet size for growing money, called Kelly. You bet 2.5 times that, borrowing if you need to.",
  "data": [
   [
    "Average return",
    "11.9% a year"
   ],
   [
    "Swings (volatility)",
    "23% a year"
   ],
   [
    "Cash pays, loans cost",
    "3.0% a year"
   ]
  ],
  "ask": "How fast does your money grow each year?",
  "choices": [
   {
    "label": "-6.36%",
    "value": -6.36,
    "trap": null,
    "text": null
   },
   {
    "label": "40.43%",
    "value": 40.43,
    "trap": "no_variance_drag",
    "text": "You forgot that big swings eat into growth. Losing 50% needs a 100% gain to recover."
   },
   {
    "label": "-53.15%",
    "value": -53.15,
    "trap": "variance_drag_without_half",
    "text": "You took off twice as much as you should for the swings."
   },
   {
    "label": "-30.60%",
    "value": -30.6,
    "trap": "kelly_fraction_ignores_rf",
    "text": "You sized the bet without taking off what cash pays."
   }
  ]
 },
 {
  "id": "F07_am_put_03",
  "title": "The early exit",
  "lesson": "Being able to use it early adds value, and the price tree counts that.",
  "exact": "Price an AMERICAN put option with S0 = 102, strike K = 109, time to expiry T = 1.0 years, volatility sigma = 33%, continuously compounded risk-free rate r = 4.0%, no dividends.\n\nUse a 3-step Cox-Ross-Rubinstein binomial tree: dt = T/3, u = exp(sigma*sqrt(dt)), d = 1/u, risk-neutral probability p = (exp(r*dt) - d)/(u - d), and discount each step by exp(-r*dt).\n\nGive the option value to 4 decimal places.",
  "intro": "You hold the right to sell a share for 109 on any day in the next 1 years.",
  "data": [
   [
    "Share price now",
    "102"
   ],
   [
    "Swings (volatility)",
    "33% a year"
   ],
   [
    "Interest rate",
    "4.0%"
   ]
  ],
  "ask": "What is that right worth, using a three-step price tree?",
  "choices": [
   {
    "label": "7.0000",
    "value": 7,
    "trap": "intrinsic_value_today",
    "text": "That's what you'd get by using it right now. The chance to wait is worth something too."
   },
   {
    "label": "15.7613",
    "value": 15.7613,
    "trap": "european_value_no_early_exercise",
    "text": "You assumed it can only be used on the last day. Being able to use it early makes it worth more."
   },
   {
    "label": "16.1305",
    "value": 16.1305,
    "trap": null,
    "text": null
   }
  ]
 },
 {
  "id": "F02_sharpe_ac_03",
  "title": "Months that follow",
  "lesson": "Months that follow each other make the yearly risk bigger than the usual shortcut says.",
  "exact": "A hedge fund's monthly excess returns (over cash) have a mean of 1.16% and a standard deviation of 4.7%. The returns are positively serially correlated: they follow a stationary AR(1) process with first-order autocorrelation rho = 0.50 (a common pattern for funds holding illiquid, mark-to-model assets).\n\nTreat the annual excess return as the sum of the 12 monthly excess returns. What is the Sharpe ratio of the ANNUAL excess return (annual mean divided by annual standard deviation)? Give the answer to 3 decimal places.",
  "intro": "A fund's months follow each other: a good one is often followed by another.",
  "data": [
   [
    "Average month, above cash",
    "1.16%"
   ],
   [
    "Typical monthly swing",
    "4.7%"
   ],
   [
    "Link between months (autocorrelation)",
    "0.50"
   ]
  ],
  "ask": "What is its yearly Sharpe ratio, the return for each unit of risk?",
  "choices": [
   {
    "label": "1.405",
    "value": 1.405,
    "trap": "sign_flipped_autocorrelation",
    "text": "You assumed good months are followed by bad ones. Here it's the other way round."
   },
   {
    "label": "0.524",
    "value": 0.524,
    "trap": null,
    "text": null
   },
   {
    "label": "0.494",
    "value": 0.494,
    "trap": "asymptotic_formula_not_q12",
    "text": "You used a shortcut meant for very long periods, not 12 months."
   },
   {
    "label": "0.855",
    "value": 0.855,
    "trap": "sqrt12_scaling",
    "text": "You scaled up with the usual square root of 12. That only works when one month tells you nothing about the next."
   }
  ]
 }
];
