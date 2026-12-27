# ✿ Portfolio Risk Analyzer

Type in your stocks and get an honest opinion, in pink. The example portfolio is beauty and fashion, because risk analysis deserves better outfits.

![Overview](results/overview.png)

## What it shows
- **Overview:** value over time, allocation, drawdown, and daily returns with 95% Value at Risk
- **Risk:** which stocks move together, and each stock's share of the money compared with its share of the risk
- **What if?:** your mix against 4,000 random ways to split the same money
- **Reality check:** would the daily risk warning have worked in the past?
- **The fine print:** Sharpe ratio, worst drawdown, Value at Risk and expected shortfall

![Risk](results/risk.png)
![What if](results/what_if.png)

## Does it actually work?
Risk numbers are easy to print and easy to get wrong, so I tested them out of sample: each decision uses only earlier days (1,004 test days).

| Test | Result |
|---|---|
| 95% Value at Risk for the example portfolio | Broken on 5.8% of days (target 5%). Kupiec test p = 0.27, so no sign the model is wrong |
| Calmest mix of 15 stocks, chosen again every month | 13.6% yearly volatility, compared with 22.2% for an equal split: **39% less risk** |

![Reality check](results/reality_check.png)

I picked the 15 stocks myself and they all still exist today, so the returns would flatter any strategy. Trading costs are ignored. The Kupiec test checks how many days broke the limit, not whether they came in clusters.

## Example (saved data, Dec 2021 to Dec 2026)
ELF 30%, ULTA 25%, LULU 20%, BBWI 15%, EL 10%:
- $10,000 became $16,728, but the worst drop from a peak was 68%
- ELF was 30% of the money and 42% of the risk

## Run it
```
pip install -r requirements.txt
python app.py         # tick "Use sample data" to run without internet
python basic_app.py   # the simple first version
python reality_check.py   # repeat the out-of-sample tests
python -m pytest      # tests
```

## Files
`stock_data.py` gets prices · `risk_math.py` basic math · `advanced_math.py` extra risk measures · `reality_check.py` out-of-sample tests · `app.py` the window

## Limits
Past prices do not predict the future. The Sharpe ratio assumes a 4% safe rate. Volatility and the random mixes assume fixed weights, while the value chart assumes buy and hold. Not financial advice.
