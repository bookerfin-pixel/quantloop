"""Tests for bot/funds_strategy.py, the rules of the funds lane. The agent may add to this file when it adds a rule."""
import numpy as np
import pandas as pd
import pytest

from bot import funds_strategy
from bot.strategy import Target


def bars(closes):
    closes = [float(c) for c in closes]
    return pd.DataFrame({"date": pd.bdate_range("2024-01-01", periods=len(closes)), "open": [closes[0]] + closes[:-1], "close": closes})


EMPTY = pd.DataFrame({"date": pd.to_datetime([]), "open": [], "close": []})


@pytest.mark.parametrize("name", sorted(funds_strategy.FUND_STRATEGIES))
def test_every_rule_answers_for_every_fund_with_a_weight_and_a_reason(name):
    candles = {"AAA": bars(np.linspace(100, 150, 300)), "BBB": bars(np.linspace(100, 60, 300)), "CCC": bars([50] * 300)}
    out = funds_strategy.get(name)(candles, {"weights": {"AAA": 0.4, "BBB": 0.4}, "lookback_days": 252}, {})
    assert set(out) == set(candles)
    for symbol, t in out.items():
        assert isinstance(t, Target) and 0.0 <= t.weight <= 1.0 and t.reason, symbol
    assert out["CCC"].weight == 0.0 and "not one of the funds" in out["CCC"].reason


@pytest.mark.parametrize("name", sorted(funds_strategy.FUND_STRATEGIES))
def test_every_rule_is_flat_in_the_words_the_engine_looks_for_when_a_fund_has_too_few_days(name):
    out = funds_strategy.get(name)({"AAA": bars([100]), "BBB": EMPTY}, {"weights": {"AAA": 0.5, "BBB": 0.5}, "lookback_days": 252}, {})
    assert out["AAA"].weight == 0.0 and out["AAA"].reason.startswith("flat: only 1 candles, need ")
    assert out["BBB"].weight == 0.0 and out["BBB"].reason.startswith("flat: only 0 candles, need ")


def test_the_mix_holds_each_fund_at_its_weight_whatever_the_price_or_the_holdings():
    up, down = bars(np.linspace(100, 200, 50)), bars(np.linspace(100, 20, 50))
    for held in ({}, {"AAA": 0.9, "BBB": 0.0}):
        out = funds_strategy.fund_mix({"AAA": up, "BBB": down}, {"weights": {"AAA": 0.3333, "BBB": 0.25}}, held)
        assert out["AAA"].weight == 0.3333 and out["BBB"].weight == 0.25


def test_the_trend_rule_holds_a_fund_only_while_it_is_above_its_close_a_lookback_before():
    rose = bars([100] * 10 + [101])                      # above its close ten days before
    fell = bars([100] * 10 + [99])
    level = bars([100] * 11)                             # not above: flat
    out = funds_strategy.fund_trend({"AAA": rose, "BBB": fell, "CCC": level},
                                    {"funds": ["AAA", "BBB", "CCC"], "weight": 0.3, "lookback_days": 10}, {})
    assert out["AAA"].weight == 0.3 and out["AAA"].reason.startswith("long: close is +1.00% over 10 trading days")
    assert out["BBB"].weight == 0.0 and "not above zero" in out["BBB"].reason
    assert out["CCC"].weight == 0.0
    short = funds_strategy.fund_trend({"AAA": rose.iloc[:10]}, {"funds": ["AAA"], "weight": 0.3, "lookback_days": 10}, {})
    assert short["AAA"].reason == "flat: only 10 candles, need 11"


def test_weights_can_be_given_as_a_mapping_or_as_a_list_with_one_weight_each():
    assert funds_strategy._weights({"weights": {"AAA": 0.2, "BBB": 0.3}}) == {"AAA": 0.2, "BBB": 0.3}
    assert funds_strategy._weights({"funds": ["AAA", "BBB"], "weight": 0.1}) == {"AAA": 0.1, "BBB": 0.1}
    assert funds_strategy._weights({"funds": ["AAA", "BBB", "CCC", "DDD"]}) == {s: 0.25 for s in ("AAA", "BBB", "CCC", "DDD")}
    assert funds_strategy._weights({}) == {}
    with pytest.raises(KeyError):
        funds_strategy.get("no_such_rule")
