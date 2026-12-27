"""
risk_math.py
------------
STEP 2 of the project: do the MATH.

This file takes the clean price table from stock_data.py plus the dollar
amounts the user typed, and works out how the portfolio did and how
risky it is.

Words used in this file:
    weight      -> what share of your money is in each stock (e.g. 40%)
    return      -> how much a price went up or down, in percent
    volatility  -> how much the returns jump around (= risk).
                   Calculated with the standard deviation.
    covariance  -> a number that says if two stocks tend to move
                   together (both up / both down) or not
"""

import numpy as np    # numpy = math with lists of numbers (square root, multiplying)

# The stock market is open about 252 days a year (365 minus weekends and holidays).
# We use this to turn "per day" numbers into "per year" numbers.
TRADING_DAYS_PER_YEAR = 252


def calculate_weights(amounts):
    """
    Turn dollar amounts into weights (percent of the total).

    Example: {"LULU": 3000, "SBUX": 1000}  ->  {"LULU": 0.75, "SBUX": 0.25}
    because 3000 is 75% of 4000 and 1000 is 25% of 4000.
    """
    total = sum(amounts.values())
    weights = {}
    for ticker, amount in amounts.items():
        weights[ticker] = amount / total
    return weights


def daily_returns(prices):
    """
    Daily return = how much the price changed from yesterday, in percent.

        return today = (price today - price yesterday) / price yesterday

    Example: price goes from $100 to $102  ->  return = 0.02 = +2%

    pandas does this for every stock and every day with pct_change().
    The first day has no "yesterday", so we drop it with dropna().
    """
    return prices.pct_change().dropna()


def stock_statistics(prices, returns):
    """
    For each stock on its own, work out:
        - the average yearly return (how much it grows in a typical year)
        - the yearly volatility (how bumpy the ride is)
        - the total change over the whole period

    Returns a dictionary like:
        {"LULU": {"avg_return": 0.12, "volatility": 0.35, "total_change": 0.40}, ...}
    """
    stats = {}

    for ticker in prices.columns:
        r = returns[ticker]

        # Average daily return x 252 days = average yearly return.
        avg_return = r.mean() * TRADING_DAYS_PER_YEAR

        # Standard deviation of daily returns x square root of 252 = yearly volatility.
        # (Risk grows with the SQUARE ROOT of time, not straight with time.)
        volatility = r.std() * np.sqrt(TRADING_DAYS_PER_YEAR)

        # Total change = last price compared to first price.
        total_change = prices[ticker].iloc[-1] / prices[ticker].iloc[0] - 1

        stats[ticker] = {
            "avg_return": avg_return,
            "volatility": volatility,
            "total_change": total_change,
        }

    return stats


def portfolio_volatility(returns, weights):
    """
    The risk of the WHOLE portfolio, using the covariance matrix.

    1. The covariance matrix is a table that says, for every pair of
       stocks, whether they move together. pandas makes it with .cov().
       We multiply by 252 to make it yearly.
    2. The standard formula for portfolio risk is:

           volatility = square root of ( w x Covariance x w )

       where w is the list of weights. The @ sign means
       "matrix multiplication" in numpy.

    If the stocks do NOT always move together, this number is smaller
    than the risk of the stocks on their own. That is diversification.
    """
    covariance = returns.cov() * TRADING_DAYS_PER_YEAR

    # Put the weights in the same order as the covariance table's columns.
    w = np.array([weights[ticker] for ticker in returns.columns])

    return np.sqrt(w @ covariance.values @ w)


def portfolio_value_over_time(prices, amounts):
    """
    How much is the whole portfolio worth on each day? (for the line chart)

    1. On day one, each dollar amount buys some shares:
           shares = amount / first-day price
       ($1000 of a $50 stock = 20 shares)
    2. Every day after, each stock is worth:  shares x that day's price
    3. Add the stocks together = total portfolio value for that day.

    Returns a pandas Series: one dollar value per day.
    """
    total_value = 0
    for ticker, amount in amounts.items():
        shares = amount / prices[ticker].iloc[0]
        total_value = total_value + shares * prices[ticker]
    return total_value


def risk_level(volatility):
    """
    Give the volatility a friendly label so it is easy to understand.
    (These cut-offs are a simple rule of thumb for this project.)
    """
    if volatility < 0.15:
        return "Low"
    elif volatility < 0.25:
        return "Medium"
    else:
        return "High"


def analyze_portfolio(prices, amounts):
    """
    The main function: runs all the math and returns every result
    in one dictionary, ready for the screen to display.
    """
    weights = calculate_weights(amounts)
    returns = daily_returns(prices)
    stats = stock_statistics(prices, returns)

    # Portfolio average return = each stock's return x its weight, added up.
    avg_return = 0
    for ticker in amounts:
        avg_return = avg_return + weights[ticker] * stats[ticker]["avg_return"]

    volatility = portfolio_volatility(returns, weights)
    value = portfolio_value_over_time(prices, amounts)

    return {
        "weights": weights,
        "stock_stats": stats,
        "value_over_time": value,
        "start_value": value.iloc[0],
        "end_value": value.iloc[-1],
        "avg_return": avg_return,
        "volatility": volatility,
        "risk_level": risk_level(volatility),
        "start_date": prices.index[0],
        "end_date": prices.index[-1],
    }
