"""Signal logic for the funds lane (bot/funds.py). THE AGENT MAY EDIT THIS FILE.

The funds lane puts ideas on paper on daily bars of exchange traded funds: stocks, bonds, gold, commodities. It
is apart from the hourly crypto loop and from bot/strategy.py, and nothing here can take a slot.

Contract
--------
A fund strategy is a function registered with @register("name"):

    def my_rule(candles, params, current_weights) -> dict[symbol, Target]

candles         : {symbol: DataFrame[date, open, close]} daily, oldest first, closed days only, adjusted for
                  splits and dividends. The last row is the newest closed day. A fund that has not begun yet
                  has an empty frame.
params          : the `params` mapping from configs/funds/<idea>.yaml
current_weights : {symbol: weight} held now
returns         : {symbol: Target(weight, reason)}; weights are shares of the account from 0 to 1 and what
                  they leave over sits in cash. No shorts and no borrowing: the engine scales a book whose
                  weights add up to more than 1.

A strategy keeps nothing from one day to the next, as in bot/strategy.py, and it reads no file: what it knows
is what it is handed. One that cannot decide for lack of days answers a weight of zero with a reason of exactly
this shape: `flat: only N candles, need M`.

Every fill costs what configs/funds.yaml says (5 bps a side until a broker is named), so a round trip in a
fund costs about a third of one in a coin. Prefer few, large, well explained moves all the same.
"""
from __future__ import annotations

from typing import Callable

import pandas as pd

from bot.strategy import Target

FUND_STRATEGIES: dict[str, Callable] = {}


def register(name: str):
    def deco(fn):
        FUND_STRATEGIES[name] = fn
        return fn
    return deco


def get(name: str) -> Callable:
    if name not in FUND_STRATEGIES:
        raise KeyError(f"unknown fund strategy {name!r}; registered: {sorted(FUND_STRATEGIES)}")
    return FUND_STRATEGIES[name]


def _weights(params: dict) -> dict[str, float]:
    """`weights` as a mapping of symbol to weight, or `funds` (a list) each at `weight`."""
    if isinstance(params.get("weights"), dict):
        return {str(s): float(w) for s, w in params["weights"].items()}
    funds = [str(s) for s in params.get("funds", [])]
    each = float(params.get("weight", 1.0 / len(funds) if funds else 0.0))
    return {s: each for s in funds}


@register("fund_mix")
def fund_mix(candles: dict[str, pd.DataFrame], params: dict, current_weights: dict[str, float]) -> dict[str, Target]:
    """Constant mix: each named fund at its weight, always. The engine's band sets a holding back once it has
    drifted that far, which sells a little of what rose and buys a little of what fell. It takes no view."""
    want = _weights(params)
    need = int(params.get("min_candles", 2))
    out: dict[str, Target] = {}
    for symbol, df in candles.items():
        if symbol not in want:
            out[symbol] = Target(0.0, "flat: not one of the funds this rule holds")
        elif len(df) < need:
            out[symbol] = Target(0.0, f"flat: only {len(df)} candles, need {need}")
        else:
            out[symbol] = Target(want[symbol], f"hold: the mix keeps {symbol} at {want[symbol]:.3f} whatever the price does")
    return out


@register("fund_trend")
def fund_trend(candles: dict[str, pd.DataFrame], params: dict, current_weights: dict[str, float]) -> dict[str, Target]:
    """Slow trend, long or cash, fund by fund: each named fund is held at its weight while its last close is
    above its close `lookback_days` trading days before, and its share sits in cash otherwise. 252 trading days
    is a year, the lookback the published work on trend across markets leans on."""
    want = _weights(params)
    days = int(params.get("lookback_days", 252))
    need = days + 1
    out: dict[str, Target] = {}
    for symbol, df in candles.items():
        if symbol not in want:
            out[symbol] = Target(0.0, "flat: not one of the funds this rule holds")
            continue
        if len(df) < need:
            out[symbol] = Target(0.0, f"flat: only {len(df)} candles, need {need}")
            continue
        close = df["close"].astype(float).to_numpy()
        ret = close[-1] / close[-1 - days] - 1.0
        if ret > 0:
            out[symbol] = Target(want[symbol], f"long: close is {ret:+.2%} over {days} trading days, above zero -> weight {want[symbol]:.3f}")
        else:
            out[symbol] = Target(0.0, f"flat: close is {ret:+.2%} over {days} trading days, not above zero")
    return out
