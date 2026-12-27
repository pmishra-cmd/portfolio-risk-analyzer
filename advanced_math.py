"""
advanced_math.py - the extra risk measures. Builds on risk_math.py.

    Sharpe ratio       reward per unit of risk
    drawdown           how far the portfolio is below its best day so far
    Value at Risk      a bad day: only 5% of days were worse than this
    expected shortfall the average of those worst 5% of days
    risk contribution  which stock the risk is really coming from
    random portfolios  thousands of other ways to split the same money
"""
import numpy as np

from risk_math import TRADING_DAYS_PER_YEAR as YEAR
from risk_math import daily_returns

SAFE_RATE = 0.04      # assumed yearly return of a very safe investment


def analyze(prices, amounts, random_count=4000, seed=3000):
    returns = daily_returns(prices)
    weights = np.array([amounts[t] for t in prices.columns], dtype=float)
    weights /= weights.sum()

    # Buy and hold: buy shares on day one and never touch them.
    shares = weights * sum(amounts.values()) / prices.iloc[0].values
    value = (prices * shares).sum(axis=1)
    daily = value.pct_change().dropna()
    var = -np.quantile(daily, 0.05)

    mean, cov = returns.mean().values * YEAR, returns.cov().values * YEAR
    volatility = float(np.sqrt(weights @ cov @ weights))

    # Random weights that are positive and add up to 100%.
    mixes = np.random.default_rng(seed).dirichlet(np.ones(len(weights)), random_count)
    mix_risk = np.sqrt(np.einsum("ij,jk,ik->i", mixes, cov, mixes))

    return {
        "value": value,
        "daily": daily,
        "drawdown": value / value.cummax() - 1,
        "var_95": float(var),
        "shortfall_95": float(-daily[daily <= -var].mean()),
        "sharpe": float((weights @ mean - SAFE_RATE) / volatility),
        "correlation": returns.corr(),
        "weights": weights,
        # These add up to 100%: each stock's share of the portfolio's variance.
        "risk_share": weights * (cov @ weights) / volatility ** 2,
        "mix_risk": mix_risk,
        "mix_return": mixes @ mean,
        "my_point": (volatility, float(weights @ mean)),
        "calmest_mix": dict(zip(prices.columns, mixes[mix_risk.argmin()])),
    }
