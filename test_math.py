import numpy as np
import pandas as pd
import pytest

import advanced_math
import risk_math
import stock_data

MONEY = {"ELF": 1000, "ULTA": 1000, "LULU": 1000, "BBWI": 1000, "EL": 1000}


@pytest.fixture(scope="module")
def result():
    prices = stock_data.load_sample_prices(list(MONEY), "5 years")
    return prices, advanced_math.analyze(prices, MONEY)


def test_matches_the_original_app(result):
    prices, a = result
    basic = risk_math.analyze_portfolio(prices, MONEY)
    assert a["my_point"][0] == pytest.approx(basic["volatility"])
    assert a["value"].iloc[-1] == pytest.approx(basic["end_value"])


def test_risk_shares_add_to_100_percent(result):
    assert result[1]["risk_share"].sum() == pytest.approx(1)


def test_five_percent_of_days_are_worse_than_var(result):
    a = result[1]
    assert (a["daily"] < -a["var_95"]).mean() == pytest.approx(.05, abs=.002)
    assert a["shortfall_95"] > a["var_95"]


def test_drawdown_on_a_tiny_example():
    prices = pd.DataFrame({"X": [100.0, 120.0, 60.0, 90.0]})
    assert advanced_math.analyze(prices, {"X": 100})["drawdown"].min() == pytest.approx(-.5)


def test_random_mixes_never_beat_perfect_math(result):
    prices, a = result
    cov = risk_math.daily_returns(prices).cov().values * 252
    inv = np.linalg.inv(cov).sum()
    assert a["mix_risk"].min() >= np.sqrt(1 / inv) - 1e-9


def test_var_backtest_on_perfectly_random_days():
    import reality_check
    days = np.random.default_rng(1).normal(0, .01, 20_000)
    assert reality_check.var_backtest(days)["rate"] == pytest.approx(.05, abs=.006)


def test_backtest_never_peeks_at_the_future():
    import reality_check
    days = np.random.default_rng(2).normal(0, .01, 400)
    changed = days.copy()
    changed[350:] = 9.0
    a, b = (reality_check.var_backtest(d)["limits"] for d in (days, changed))
    assert (a[:101] == b[:101]).all()


def test_calmest_weights():
    import reality_check
    w = reality_check.calmest_weights(np.diag([1.0, 4.0]))
    assert w == pytest.approx([.8, .2])
    w = reality_check.calmest_weights(np.array([[1, 1.8, 0], [1.8, 4, 0], [0, 0, 2]], float))
    assert (w >= 0).all() and w.sum() == pytest.approx(1)
