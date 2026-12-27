"""
stock_data.py
-------------
STEP 1 of the project: GET the stock prices.

This file has one job: give the rest of the program a clean table of
stock prices. It can get the prices in two ways:

    1. Online  -> download real prices from Yahoo Finance (yfinance library)
    2. Offline -> read them from the file "sample_prices.csv"
                  (a backup, in case there is no internet during the demo)

The table we return looks like this (one row per day, one column per stock):

    Date         LULU     SBUX
    2024-01-02   502.10   93.20
    2024-01-03   498.75   92.80
    ...
"""

import os                 # used to build the path to sample_prices.csv
import pandas as pd       # pandas = Excel-like tables inside Python
import yfinance as yf     # yfinance = free stock prices from Yahoo Finance


# How many calendar days go into each time period the user can pick.
PERIODS = {
    "6 months": 182,
    "1 year": 365,
    "2 years": 730,
    "5 years": 1825,
}

# The backup file sits in the same folder as this Python file.
SAMPLE_FILE = os.path.join(os.path.dirname(__file__), "sample_prices.csv")


def download_prices(tickers, period):
    """
    Download daily closing prices for the given tickers from Yahoo Finance.

    tickers -> a list such as ["LULU", "SBUX"]
    period  -> one of the keys in PERIODS, such as "1 year"

    Returns a pandas table of prices (rows = days, columns = tickers).
    """
    days = PERIODS[period]
    end_date = pd.Timestamp.today()
    start_date = end_date - pd.Timedelta(days=days)

    # auto_adjust=True gives "adjusted" prices: they already include
    # dividends and stock splits, so the returns we calculate are fair.
    data = yf.download(
        tickers,
        start=start_date,
        end=end_date,
        auto_adjust=True,
        progress=False,
    )

    # If nothing came back at all, there is probably no internet.
    if data.empty:
        raise ValueError("Could not download any prices. Check your internet connection.")

    # We only need the "Close" column (the price at the end of each day).
    prices = data["Close"]

    return clean_prices(prices, tickers)


def load_sample_prices(tickers, period):
    """
    Read prices from sample_prices.csv instead of the internet.
    Works exactly like download_prices, but offline.
    """
    # index_col="Date" makes the Date column the row labels,
    # parse_dates=True turns the text "2024-01-02" into a real date.
    all_prices = pd.read_csv(SAMPLE_FILE, index_col="Date", parse_dates=True)

    # Make sure every ticker the user typed is in the file.
    missing = [t for t in tickers if t not in all_prices.columns]
    if missing:
        available = ", ".join(all_prices.columns)
        raise ValueError(
            "These stocks are not in the sample file: " + ", ".join(missing)
            + "\n\nSample stocks you can use: " + available
        )

    # Keep only the chosen stocks and only the chosen time period.
    prices = all_prices[tickers]
    start_date = prices.index[-1] - pd.Timedelta(days=PERIODS[period])
    prices = prices[prices.index >= start_date]

    return clean_prices(prices, tickers)


def clean_prices(prices, tickers):
    """
    Real-world data is messy, so we tidy it up before doing any math.

    - Yahoo only sends days when the stock market was open, so weekends
      and holidays are already left out.
    - Sometimes one stock is missing a price on a day. We copy the price
      from the day before ("forward fill"), because a missing price
      means "the price did not change".
    - Any row that still has a gap (for example, before a company
      started trading) is removed.
    """
    # If only one stock was asked for, pandas may give a single column
    # (a "Series"). We turn it into a table so the rest of the code is the same.
    if isinstance(prices, pd.Series):
        prices = prices.to_frame(name=tickers[0])

    # Find tickers that came back completely empty -> they are not real stocks.
    bad_tickers = [t for t in tickers if t not in prices.columns or prices[t].isna().all()]
    if bad_tickers:
        raise ValueError(
            "No prices found for: " + ", ".join(bad_tickers)
            + "\n\nPlease check the spelling of the ticker symbol."
        )

    prices = prices[tickers]      # put the columns in the same order the user typed them
    prices = prices.ffill()       # fill small gaps with the previous day's price
    prices = prices.dropna()      # drop any day that still has a missing price

    if len(prices) < 20:
        raise ValueError("Not enough price history to analyze. Try a longer time period.")

    return prices
