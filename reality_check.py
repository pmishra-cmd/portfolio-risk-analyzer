"""
reality_check.py - do the risk numbers actually work?     python reality_check.py

Every test here is OUT OF SAMPLE: each day's decision uses only earlier days.

Test 1: Value at Risk. We warn "tomorrow should be worse than this only 5% of the
        time". Then we count how often it really was.
Test 2: Calm portfolios. Every month, pick the mix that looked calmest over the
        last year. Is it still calmer next month than splitting the money equally?
"""
import json
import math

import numpy as np

import advanced_math
import stock_data
from risk_math import TRADING_DAYS_PER_YEAR as YEAR
from risk_math import daily_returns

WINDOW, MONTH = 250, 21


def var_backtest(daily, level=0.05, window=WINDOW):
    """daily = numpy array of daily portfolio returns."""
    limits = np.array([np.quantile(daily[t - window:t], level) for t in range(window, len(daily))])
    actual = daily[window:]
    broken = actual < limits
    n, x = len(broken), int(broken.sum())
    return {"limits": limits, "actual": actual, "broken": broken, "days": n, "breaches": x,
            "rate": x / n, "p_value": kupiec(n, x, level)}


def kupiec(n, x, p):
    """Kupiec test: a small p-value (under 0.05) means the VaR model is probably wrong."""
    def log_likelihood(q):
        return (x * math.log(q) if x else 0) + ((n - x) * math.log(1 - q) if n > x else 0)
    ratio = max(0.0, 2 * (log_likelihood(x / n) - log_likelihood(p)))
    return math.erfc(math.sqrt(ratio / 2))        # chi-squared with 1 degree of freedom


def calmest_weights(cov):
    """Lowest-risk weights without short selling: solve, drop negative weights, repeat."""
    keep = np.arange(len(cov))
    while True:
        w = np.linalg.solve(cov[np.ix_(keep, keep)], np.ones(len(keep)))
        w /= w.sum()
        if (w >= 0).all():
            full = np.zeros(len(cov))
            full[keep] = w
            return full
        keep = keep[w > 0]


def calm_backtest(returns, window=WINDOW):
    """returns = days x stocks. Weights are reset every month."""
    equal, calm = [], []
    for start in range(window, len(returns), MONTH):
        w = calmest_weights(np.cov(returns[start - window:start].T))
        month = returns[start:start + MONTH]
        equal.append(month.mean(axis=1))
        calm.append(month @ w)
    equal, calm = np.concatenate(equal), np.concatenate(calm)
    vol = lambda r: float(r.std(ddof=1) * np.sqrt(YEAR))
    yearly = lambda r: float(np.prod(1 + r) ** (YEAR / len(r)) - 1)
    return {"days": len(equal), "equal_volatility": vol(equal), "calm_volatility": vol(calm),
            "equal_yearly_return": yearly(equal), "calm_yearly_return": yearly(calm)}


def main():
    names = ["AAPL", "AMZN", "BBWI", "COTY", "DIS", "EL", "ELF", "KO", "LULU", "NKE", "SBUX", "SIG", "TGT", "TPR", "ULTA"]
    everything = daily_returns(stock_data.load_sample_prices(names, "5 years"))
    # The app's example portfolio, bought once and held (same as the app's chart).
    money = {"ELF": 3000, "ULTA": 2500, "LULU": 2000, "BBWI": 1500, "EL": 1000}
    prices = stock_data.load_sample_prices(list(money), "5 years")
    var = var_backtest(advanced_math.analyze(prices, money)["daily"].values)
    out = {"var": {k: var[k] for k in ("days", "breaches", "rate", "p_value")}, "calm": calm_backtest(everything.values)}
    with open("results/reality_check.json", "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
