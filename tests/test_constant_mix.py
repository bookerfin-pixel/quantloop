"""Tests for the constant_mix strategy: the named coins at their weight, whatever the candles or the holdings say."""
import numpy as np
import pandas as pd

from bot import strategy


def _candles(drift, n=24 * 40):
    t = 1_700_000_000 // 86400 * 86400 + np.arange(n) * 3600
    p = 100 * np.exp(drift * np.arange(n))
    mk = lambda p: pd.DataFrame({"time": t, "open": p, "high": p, "low": p, "close": p,
                                 "vwap": p, "volume": 1.0, "count": 1})
    return {"BTC": mk(p), "ETH": mk(p * 0.05), "SOL": mk(p)}


def test_the_named_coins_at_their_weight_and_every_other_pair_flat():
    out = strategy.constant_mix(_candles(0.001), {"pairs": ["BTC", "ETH"], "weight": 0.25}, {})
    assert out["BTC"].weight == 0.25 and out["ETH"].weight == 0.25 and out["SOL"].weight == 0.0
    assert "constant mix" in out["BTC"].reason and "not one of the coins" in out["SOL"].reason


def test_it_takes_no_view_the_same_whatever_the_price_or_the_holdings():
    params = {"pairs": ["BTC"], "weight": 0.2}
    up = strategy.constant_mix(_candles(0.002), params, {"BTC": 0.31})
    down = strategy.constant_mix(_candles(-0.002), params, {"BTC": 0.02})
    assert up["BTC"].weight == down["BTC"].weight == 0.2
    assert strategy.get("constant_mix") is strategy.constant_mix


def test_a_coin_with_under_a_day_of_candles_is_left_alone_in_the_words_the_engine_looks_for():
    out = strategy.constant_mix(_candles(0.0, n=3), {"pairs": ["BTC"], "weight": 0.2}, {})
    assert out["BTC"].weight == 0.0 and out["BTC"].reason == "flat: only 3 candles, need 24"
    day = strategy.constant_mix(_candles(0.0, n=24), {"pairs": ["BTC"], "weight": 0.2}, {})
    assert day["BTC"].weight == 0.2
