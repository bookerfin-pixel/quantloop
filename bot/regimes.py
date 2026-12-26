"""Does an idea work in more than one kind of market? PROTECTED.

    python -m bot.regimes --config configs/challenger1.yaml

Fin's first bot (2025) only worked in a market that never came. This replays a config over the history on
file, as the bench does, cuts the run into every window of 60 days (the length of a test's first look),
one starting each day, and sorts the windows by what the equal weight basket did in each: fell 10% or
more, rose 10% or more, or neither. For each kind it gives the idea's skill, which is its net return less
the basket held at the idea's own average exposure, so that a book is not praised for sitting out a fall
it would have sat out anyway, nor for riding a rise.

Windows that start a day apart share most of their days, so the count that matters is the one of separate
windows, end to end, and a kind with fewer than three of those is not judged. All of it is in sample: it
can show that an idea lives in one kind of market, never that it will work in the next. It reads, prints
and writes nothing.
"""
from __future__ import annotations

import argparse

import numpy as np

from . import backtest, bench, config

WINDOW_DAYS = 60
MOVE = 0.10             # a basket move of this size or more over a window is a fall or a rise
LEAST_SEPARATE = 3      # separate windows of a kind before that kind is judged
KINDS = ("falling", "flat", "rising")


def kind_of(move: float) -> str:
    return "falling" if move <= -MOVE else "rising" if move >= MOVE else "flat"


def windows(net: np.ndarray, basket: np.ndarray, exposure: float, days: int = WINDOW_DAYS) -> list[dict]:
    """Every window of `days` days, one starting each day: the basket's move, the book's, and its skill."""
    net, basket = np.asarray(net, dtype=float), np.asarray(basket, dtype=float)
    out = []
    for i in range(len(net) - days + 1):
        market = float(np.prod(1.0 + basket[i:i + days]) - 1.0)
        made = float(np.prod(1.0 + net[i:i + days]) - 1.0)
        out.append({"start": i, "kind": kind_of(market), "market": market, "net": made,
                    "skill": made - exposure * market})
    return out


def separate(starts: list[int], days: int = WINDOW_DAYS) -> int:
    """The most windows among `starts` that share no day."""
    n, free = 0, None
    for s in sorted(starts):
        if free is None or s >= free:
            n, free = n + 1, s + days
    return n


def by_kind(rows: list[dict], days: int = WINDOW_DAYS) -> dict[str, dict]:
    out = {}
    for kind in KINDS:
        of = [r for r in rows if r["kind"] == kind]
        apart = separate([r["start"] for r in of], days)
        out[kind] = {"windows": len(of), "separate": apart, "judged": apart >= LEAST_SEPARATE,
                     "net": float(np.mean([r["net"] for r in of])) if of else None,
                     "skill": float(np.mean([r["skill"] for r in of])) if of else None,
                     "ahead": float(np.mean([r["skill"] > 0 for r in of])) if of else None}
    return out


def line(kinds: dict[str, dict]) -> str:
    """The one line a ledger entry carries. gate/check_ledger.py looks for its first word and its last two."""
    said = []
    for k in KINDS:
        v = kinds[k]
        said.append(f"{k} {v['skill']:+.1%} skill, ahead in {v['ahead']:.0%} ({v['separate']} separate)"
                    if v["judged"] else f"{k} not judged ({v['separate']} separate)")
    judged = [k for k in KINDS if kinds[k]["judged"]]
    good = [k for k in judged if kinds[k]["skill"] > 0]
    if len(judged) < 2:
        end = "too few kinds of market in this history to say"
    elif not good:
        end = "ahead in no kind of market"
    elif len(good) == 1:
        end = f"ONE MARKET ONLY: ahead only when the market is {good[0]}"
    else:
        end = f"ahead in {len(good)} of {len(judged)} kinds of market"
    return f"Regimes: {'; '.join(said)}; {end}. In sample."


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--days", type=int, default=None, help="only the last so many days (default: all of the history)")
    args = ap.parse_args(argv)
    config.prepare()
    rcfg = config.risk_cfg()
    cfg = config.load_yaml(config.ROOT / args.config)
    s, _ = bench.replay(backtest.load_cached_candles(list(rcfg["pairs"])), rcfg, cfg, days=args.days)
    rows = windows(s["daily"], s["basket"], s["exposure"])
    if not rows:
        print(f"the run is shorter than one window of {WINDOW_DAYS} days")
        return 1
    kinds = by_kind(rows)
    print(f"{cfg.get('hypothesis')} ({cfg['strategy']}): {len(s['daily']):,} days, average exposure {s['exposure']:.2f}, "
          f"every {WINDOW_DAYS} day window by what the basket did in it (10% or more either way, or flat)")
    for k in KINDS:
        v = kinds[k]
        if v["windows"]:
            print(f"  {k:>8}: {v['windows']:>5} windows, {v['separate']:>2} of them separate; net {v['net']:+.1%}, "
                  f"skill {v['skill']:+.1%} on average, ahead in {v['ahead']:.0%}")
        else:
            print(f"  {k:>8}: none")
    print(line(kinds))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
