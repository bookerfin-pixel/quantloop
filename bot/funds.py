"""The funds lane: ideas on daily bars of exchange traded funds, on paper from the day first seen. PROTECTED.

Crypto is one market, and three months of it have shown no edge. This lane puts the same kind of ideas on
paper on stocks, bonds, gold and commodities, through funds that hold them, beside the hourly loop and apart
from it. It is a nursery, not an account: every idea under configs/funds/ is replayed on all the history the
source gives, and the days since this job first saw the idea are read apart from the days before, because
only those are out of sample. Nothing here can take a slot, no rule leans on it, and nothing is promoted.

How an idea is replayed. A decision is taken on a day's close, on that day's bars and the ones before it,
and filled at the next day's open. A fill pays `cost_bps_per_side` of what is traded (configs/funds.yaml), a
holding is set back only once it is `rebalance_threshold` from its target, and a position is always let go
in full. Idle cash earns the daily return of the cash fund, a Treasury bill fund, on what was idle at the last
close. Prices are the source's adjusted ones, so dividends are in. The account starts on the first day its strategy can decide for every
fund it names. Its yardstick, the basket, is the idea's own funds at its own weights, bought at the same
open and never set back; skill is what the idea made less its usual share of the basket.

What is kept, and what never is. The source's terms allow personal use and forbid passing its data on, and
this repo is public. So the job asks for the prices at every run and keeps none of them: state/funds/ holds
README.md (the tables), status.json (what was read and what failed) and seen.json (the day each idea was
first seen, which cannot be moved back). A test in the gate fails if a price ever lands there.

The key. The source wants a key. Fin makes it and stores it as the repository secret TIINGO_API_KEY; the
job reads it from its own environment, sends it only in the request's header and prints it nowhere. With no
key the job says so and does nothing.

No strategy may read state/funds, by any road (the same watch in the gate as for state/wide and the rest).
`python -m bot.funds` prints the table and only reads; `--collect` is the job's.
"""

from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import math
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import yaml

from bot import funds_strategy
from bot.strategy import normalise

ROOT = Path(__file__).resolve().parents[1]
VERSION = 1
TRADING_DAYS = 252
KEY_NAME = "TIINGO_API_KEY"
TIINGO = "https://api.tiingo.com/tiingo/daily/{symbol}/prices"
HEADERS = {"User-Agent": "quantloop/1.0 (research; github.com/bookerfin-pixel/quantloop)",
           "Content-Type": "application/json"}
MAX_BYTES = 12_000_000
STALE_DAYS = 6           # calendar days: a long weekend is four, so more than this is a feed that has stopped
NEIGHBOURS = (0.5, 0.75, 1.5)   # a lookback's settings either side, for the history table


def config_path() -> Path:
    return ROOT / "configs" / "funds.yaml"


def ideas_dir() -> Path:
    return ROOT / "configs" / "funds"


def state_dir() -> Path:
    return ROOT / "state" / "funds"


def _sleep(seconds: float) -> None:
    time.sleep(seconds)


# --- the settings ----------------------------------------------------------------------------

def load_config() -> dict:
    cfg = yaml.safe_load(config_path().read_text(encoding="utf-8")) or {}
    for key in ("source", "history_start", "cost_bps_per_side", "rebalance_threshold", "cash", "funds"):
        if key not in cfg:
            raise ValueError(f"configs/funds.yaml has no {key!r}")
    if not isinstance(cfg["funds"], dict) or len(cfg["funds"]) < 2:
        raise ValueError("configs/funds.yaml names fewer than two funds")
    if str(cfg["source"]) != "tiingo":
        raise ValueError(f"configs/funds.yaml asks for a source this job does not know: {cfg['source']!r}")
    cost, band = float(cfg["cost_bps_per_side"]), float(cfg["rebalance_threshold"])
    if not (0 <= cost <= 100) or not (0 < band < 1):
        raise ValueError("configs/funds.yaml: cost_bps_per_side must be from 0 to 100 and rebalance_threshold between 0 and 1")
    cfg["funds"] = {str(k): (v or {}) for k, v in cfg["funds"].items()}
    cfg["cash"] = str(cfg["cash"])
    cfg["history_start"] = str(cfg["history_start"])
    return cfg


# --- asking the source -------------------------------------------------------------------------

def http_get(url: str, params: dict, headers: dict, timeout: float = 30.0, tries: int = 3) -> tuple[int | None, bytes, str]:
    """One GET: (http status or None, the body, a note). Tried again only when the request could not be made,
    the server failed or it said to slow down. The note never holds the headers."""
    note = ""
    for attempt in range(tries):
        try:
            r = requests.get(url, params=params, headers=headers, timeout=timeout)
        except Exception as e:  # noqa: BLE001 - any failure to ask is a note, not a crash
            note = f"{type(e).__name__}"
            _sleep(2.0 * (attempt + 1))
            continue
        if r.status_code == 429 or r.status_code >= 500:
            note = f"http {r.status_code}"
            _sleep(5.0 * (attempt + 1))
            continue
        if len(r.content) > MAX_BYTES:
            return r.status_code, b"", f"an answer of {len(r.content)} bytes, over the {MAX_BYTES} allowed"
        return r.status_code, r.content, "" if r.status_code == 200 else f"http {r.status_code}"
    return None, b"", note or "no answer"


def parse_rows(raw: bytes) -> tuple[pd.DataFrame | None, str]:
    """The source's answer as a frame of date, open and close, adjusted, oldest first; or None and why not. The
    answer may be CSV with a header line (what the job asks for: a third the size) or a JSON list of records;
    either way the columns are found by name."""
    try:
        text = raw.decode("utf-8").strip()
    except Exception:  # noqa: BLE001
        return None, "the answer is not text"
    if text.startswith("["):
        try:
            rows = json.loads(text)
        except Exception:  # noqa: BLE001
            return None, "the answer is neither CSV nor JSON"
    else:
        lines = text.splitlines()
        head = [h.strip().lower() for h in lines[0].split(",")] if lines else []
        if "date" not in head or "adjclose" not in head:
            return None, "the answer is neither CSV nor JSON"
        rows = [dict(zip(head, [v.strip() for v in line.split(",")])) for line in lines[1:] if line.strip()]
    if not isinstance(rows, list) or len(rows) < 2:
        return None, "the answer holds fewer than two days"
    days, opens, closes = [], [], []
    for row in rows:
        if not isinstance(row, dict):
            return None, "a row of the answer is not a record"
        try:
            row = {str(k).lower(): v for k, v in row.items()}          # adjClose or adjclose: the name, whatever its case
            day = str(row["date"])[:10]
            datetime.strptime(day, "%Y-%m-%d")
            o, c = float(row["adjopen"]), float(row["adjclose"])
        except Exception:  # noqa: BLE001
            return None, "a row has no date or no adjusted open and close"
        if not (math.isfinite(o) and math.isfinite(c) and o > 0 and c > 0):
            return None, f"a price on {day} is not a positive number"
        days.append(day), opens.append(o), closes.append(c)
    df = pd.DataFrame({"date": pd.to_datetime(days), "open": opens, "close": closes})
    df = df.drop_duplicates("date", keep="last").sort_values("date").reset_index(drop=True)
    if len(df) < 2:
        return None, "the answer holds fewer than two days"
    return df, ""


def tiingo_daily(symbol: str, start: str, token: str, get=http_get) -> tuple[pd.DataFrame | None, str]:
    """A fund's daily bars from `start`, adjusted for splits and dividends. The key goes in the header only.
    Asked for as CSV, a third the size of JSON; if that answer cannot be read, asked once more as JSON."""
    note = "no answer"
    for form in ("csv", "json"):
        status, raw, note = get(TIINGO.format(symbol=symbol.lower()),
                                {"startDate": start, "format": form, "resampleFreq": "daily"},
                                {**HEADERS, "Authorization": f"Token {token}"})
        if status == 404:
            return None, "the source does not know this fund"
        if status in (401, 403):
            return None, "the source refused the key"
        if status != 200:
            return None, note or f"http {status}"
        df, note = parse_rows(raw)
        if df is not None:
            return df, ""
    return None, note


# --- the bars, side by side ----------------------------------------------------------------------

def build_panel(frames: dict[str, pd.DataFrame], cash: str | None = None) -> dict:
    """Every fund on one calendar (each day on which any of them has a bar). A fund has no price before its
    first bar; a day it has no bar for after that carries its last close, and is counted."""
    idx = pd.DatetimeIndex(sorted(set().union(*[set(df["date"]) for df in frames.values()])))
    n = len(idx)
    panel = {"dates": idx, "open": {}, "close": {}, "first": {}, "last": {}, "no_bar": {}, "frames": {}}
    for sym, df in frames.items():
        s = df.set_index("date")
        first, last = int(idx.get_loc(s.index[0])), int(idx.get_loc(s.index[-1]))
        close = s["close"].reindex(idx)
        opn = s["open"].reindex(idx)
        gap = close.isna().to_numpy() & (np.arange(n) > first)
        close = close.ffill()
        opn = opn.where(~gap, close)                       # no bar: it opens and closes where it last closed
        panel["open"][sym], panel["close"][sym] = opn.to_numpy(float), close.to_numpy(float)
        panel["first"][sym], panel["last"][sym] = first, last
        panel["no_bar"][sym] = int(gap[: last + 1].sum())
        panel["frames"][sym] = pd.DataFrame({"date": idx[first:], "open": panel["open"][sym][first:],
                                             "close": panel["close"][sym][first:]})
    ret = np.zeros(n)
    if cash and cash in panel["close"]:
        c = panel["close"][cash]
        ok = np.isfinite(c[1:]) & np.isfinite(c[:-1])
        ret[1:][ok] = c[1:][ok] / c[:-1][ok] - 1.0
    panel["cash_ret"] = ret
    return panel


# --- one idea, replayed ----------------------------------------------------------------------------

def idea_weights(idea: dict) -> dict[str, float]:
    """The funds an idea names and the weight it gives each: its basket."""
    return funds_strategy._weights(dict(idea.get("params") or {}))


def replay(panel: dict, idea: dict, cfg: dict, cost_mult: float = 1.0, params: dict | None = None) -> dict:
    """The idea through every day of the panel. Returns the account by day from the day it began (None before),
    its basket, its share in the market, its fills and what they cost."""
    fn = funds_strategy.get(str(idea["strategy"]))
    params = dict(idea.get("params") or {}) if params is None else dict(params)
    names = [s for s in cfg["funds"] if s in panel["close"]]
    O, C, first = panel["open"], panel["close"], panel["first"]
    cost = float(cfg["cost_bps_per_side"]) / 10000.0 * cost_mult
    band = float(cfg["rebalance_threshold"])
    cash_ret = panel["cash_ret"]
    n = len(panel["dates"])
    empty = pd.DataFrame({"date": pd.to_datetime([]), "open": [], "close": []})
    eq, basket = np.full(n, np.nan), np.full(n, np.nan)
    expo, fills, paid = np.zeros(n), np.zeros(n, dtype=int), np.zeros(n)
    cash, units = 1.0, {s: 0.0 for s in names}
    b_cash, b_units, b_want = 1.0, {}, None
    began, pending, last, weights = None, None, {}, {}
    for t in range(n):
        if began is not None:
            if cash > 0:
                cash *= 1.0 + cash_ret[t]
            if b_cash > 0:
                b_cash *= 1.0 + cash_ret[t]
        if pending is not None:                                         # yesterday's decision, at today's open
            e_open = cash + sum(units[s] * O[s][t] for s in names if units[s])
            now = {s: units[s] * O[s][t] / e_open if units[s] else 0.0 for s in names}
            for s in names:                                             # sells first, so that buys have the cash
                gap = now[s] - pending.get(s, 0.0)
                if gap > 0 and units[s] > 0 and (gap >= band or pending.get(s, 0.0) == 0.0):
                    amount = gap * e_open
                    units[s] -= amount / O[s][t]
                    if pending.get(s, 0.0) == 0.0:
                        units[s] = 0.0
                    cash += amount * (1.0 - cost)
                    paid[t] += amount * cost / e_open
                    fills[t] += 1
            for s in names:
                gap = pending.get(s, 0.0) - now[s]
                if gap >= band and math.isfinite(O[s][t]):
                    amount = min(gap * e_open, cash / (1.0 + cost))
                    if amount <= 1e-9 * e_open:
                        continue
                    units[s] += amount / O[s][t]
                    cash -= amount * (1.0 + cost)
                    paid[t] += amount * cost / e_open
                    fills[t] += 1
            if b_want is not None and not b_units:                      # the basket: the same open, never set back
                whole = b_cash
                for s, w in b_want.items():
                    if s in O and math.isfinite(O[s][t]) and w > 0:
                        b_units[s] = w * whole / O[s][t]
                        b_cash -= w * whole
        e = cash + sum(units[s] * C[s][t] for s in names if units[s])
        weights = {s: units[s] * C[s][t] / e if units[s] else 0.0 for s in names}
        candles = {s: (panel["frames"][s].iloc[: t - first[s] + 1] if t >= first[s] else empty) for s in names}
        targets = normalise(fn(candles, params, weights))
        if began is None:
            if any(str(tg.reason).startswith("flat: only") for tg in targets.values()):
                continue                                               # it cannot decide yet for a fund it names
            began = t
            b_want = {s: w for s, w in idea_weights({"params": params}).items() if s in names}
            total = sum(b_want.values())
            if total > 1.0:
                b_want = {s: w / total for s, w in b_want.items()}
        want = {s: min(max(float(targets[s].weight), 0.0), 1.0) if s in targets else 0.0 for s in names}
        total = sum(want.values())
        if total > 1.0:
            want = {s: w / total for s, w in want.items()}
        pending = want
        last = {s: (want[s], str(targets[s].reason) if s in targets else "") for s in names}
        eq[t] = e
        expo[t] = sum(weights.values())
        basket[t] = b_cash + sum(u * C[s][t] for s, u in b_units.items())
    return {"dates": panel["dates"], "eq": eq, "basket": basket, "expo": expo, "fills": fills, "paid": paid,
            "began": began, "last": last, "weights": weights if began is not None else {}}


# --- reading a stretch of it ---------------------------------------------------------------------------

def _stats(values: np.ndarray, cash_ret: np.ndarray) -> dict:
    """values: an account at each close of a stretch, its first the starting point. Net, a year, Sharpe over cash,
    worst fall."""
    days = len(values) - 1
    if days < 1:
        return {"days": 0, "net": None, "a_year": None, "sharpe": None, "worst": None}
    r = values[1:] / values[:-1] - 1.0
    net = float(values[-1] / values[0] - 1.0)
    x = r - cash_ret
    sd = float(x.std(ddof=1)) if days > 1 else 0.0
    return {"days": days, "net": net,
            "a_year": float((1.0 + net) ** (TRADING_DAYS / days) - 1.0) if net > -1 else -1.0,
            "sharpe": float(x.mean() / sd * math.sqrt(TRADING_DAYS)) if sd > 0 else None,
            "worst": float((values / np.maximum.accumulate(values) - 1.0).min())}


def read(run: dict, panel: dict, lo: int, hi: int, usual: float | None = None) -> dict:
    """The stretch from the close of day lo to the close of day hi. usual: the share of the account the idea
    usually has in the market, for the skill figure; the stretch's own average when none is given."""
    eq, bk = run["eq"][lo: hi + 1], run["basket"][lo: hi + 1]
    cr = panel["cash_ret"][lo + 1: hi + 1]
    out = _stats(eq, cr)
    b = _stats(bk, cr)
    out.update({"basket": b["net"], "basket_a_year": b["a_year"], "basket_sharpe": b["sharpe"], "basket_worst": b["worst"]})
    days = out["days"]
    if days < 1:
        return {**out, "expo": None, "skill": None, "skill_t": None, "fills": 0, "cost": 0.0, "usual": usual}
    expo = float(run["expo"][lo: hi + 1].mean())
    usual = expo if usual is None else float(usual)
    r, rb = eq[1:] / eq[:-1] - 1.0, bk[1:] / bk[:-1] - 1.0
    d = r - usual * rb
    sd = float(d.std(ddof=1)) if days > 1 else 0.0
    years = days / TRADING_DAYS
    out.update({"expo": expo, "usual": usual, "skill": out["net"] - usual * b["net"],
                "skill_t": float(d.mean() / sd * math.sqrt(days)) if sd > 0 else None,
                "fills": int(run["fills"][lo + 1: hi + 1].sum()), "cost": float(run["paid"][lo + 1: hi + 1].sum()),
                "fills_a_year": float(run["fills"][lo + 1: hi + 1].sum() / years),
                "cost_a_year": float(run["paid"][lo + 1: hi + 1].sum() / years)})
    return out


def by_year(run: dict, panel: dict, lo: int, hi: int) -> list[tuple[int, float, float]]:
    """(year, the idea, its basket) for each calendar year of the stretch; a year the stretch cuts is that part."""
    years = panel["dates"].year.to_numpy()
    out = []
    for y in sorted(set(years[lo: hi + 1])):
        where = np.nonzero(years[lo: hi + 1] == y)[0] + lo
        a, b = max(int(where[0]) - 1, lo), int(where[-1])
        if b > a:
            out.append((int(y), float(run["eq"][b] / run["eq"][a] - 1.0), float(run["basket"][b] / run["basket"][a] - 1.0)))
    return out


# --- the ideas and the day each was first seen ---------------------------------------------------------------

def idea_signature(idea: dict) -> str:
    """Changes when the idea changes: its strategy, its params, or the code of its strategy."""
    fn = funds_strategy.get(str(idea["strategy"]))
    text = json.dumps({"strategy": str(idea["strategy"]), "params": idea.get("params") or {}}, sort_keys=True, default=str)
    return hashlib.sha256(text.encode() + inspect.getsource(fn).encode()).hexdigest()[:16]


def ideas() -> tuple[list[tuple[str, dict]], list[str]]:
    """Every idea under configs/funds/, by name, and a line for each that cannot be taken."""
    out, problems = [], []
    folder = ideas_dir()
    for path in sorted(folder.glob("*.yaml")) if folder.exists() else []:
        try:
            idea = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
            for key in ("idea", "strategy", "params"):
                if key not in idea:
                    raise ValueError(f"it has no {key!r}")
            if str(idea["idea"]) != path.stem:
                raise ValueError(f"its idea {idea['idea']!r} is not its file's name")
            funds_strategy.get(str(idea["strategy"]))
            if not idea_weights(idea):
                raise ValueError("it names no fund")
        except Exception as e:  # noqa: BLE001 - a config that cannot be taken is said, not raised
            problems.append(f"FAILED: configs/funds/{path.name} cannot be taken ({str(e)[:200]})")
            continue
        out.append((path.stem, idea))
    return out, problems


def stamp(seen: dict, found: list[tuple[str, dict]], today: str) -> dict:
    """The day each idea was first seen as it now is. One not on record, or whose signature has changed, is
    seen from today; one no longer on file keeps its line."""
    out = dict(seen)
    for name, idea in found:
        sig = idea_signature(idea)
        old = seen.get(name)
        if not (isinstance(old, dict) and old.get("signature") == sig and old.get("seen")):
            out[name] = {"signature": sig, "seen": today}
    return out


# --- the whole reading of one idea ------------------------------------------------------------------------

def study(panel: dict, idea: dict, cfg: dict, seen_day: str) -> dict:
    """One idea: its days on paper since it was first seen, and its history before that with the checks that
    ask whether the history is one setting's or one cost's luck."""
    run = replay(panel, idea, cfg)
    began, n = run["began"], len(panel["dates"])
    row = {"began": None, "forward": None, "history": None, "years": [], "double": None, "neighbours": [],
           "holds": {s: float(w) for s, w in run["weights"].items() if w > 0.0005}}
    if began is None:
        return row
    row["began"] = panel["dates"][began].strftime("%Y-%m-%d")
    k = int(np.searchsorted(panel["dates"].values, np.datetime64(seen_day), side="right")) - 1   # the day it was seen
    usual = None
    if k > began:
        row["history"] = read(run, panel, began, k)
        usual = row["history"]["expo"]
        row["years"] = by_year(run, panel, began, k)
        twice = replay(panel, idea, cfg, cost_mult=2.0)
        row["double"] = read(twice, panel, began, k)["a_year"]
        params = dict(idea.get("params") or {})
        look = int(params.get("lookback_days", 0) or 0)
        for f in NEIGHBOURS if look > 0 else ():
            other = replay(panel, idea, cfg, params={**params, "lookback_days": max(int(round(look * f)), 1)})
            if other["began"] is not None and other["began"] < k:
                h = read(other, panel, max(other["began"], began), k)
                row["neighbours"].append((max(int(round(look * f)), 1), h["a_year"], h["sharpe"], h["worst"]))
    lo = max(k, began)
    if n - 1 > lo:
        row["forward"] = read(run, panel, lo, n - 1, usual=usual)
    return row


# --- the page ----------------------------------------------------------------------------------------------

def _pct(x, signed: bool = True, digits: int = 1) -> str:
    return "" if x is None else (f"{x:+.{digits}%}" if signed else f"{x:.{digits}%}")


def _num(x, fmt: str = "+.2f") -> str:
    return "" if x is None else format(x, fmt)


def page(cfg: dict, panel: dict | None, rows: list[dict], read_funds: dict, problems: list[str], made: str) -> str:
    cost = float(cfg["cost_bps_per_side"])
    newest = panel["dates"][-1].strftime("%Y-%m-%d") if panel is not None else "none"
    lines = ["# The funds lane", "",
             f"Read on {made}, on daily bars to {newest}. Research only: no account trades on this, no rule leans on "
             f"it and nothing is promoted from here (bot/funds.py says how each figure is made). Prices are adjusted "
             f"for splits and dividends, a decision taken on a close is filled at the next open, every fill pays "
             f"{cost:g} bps of what is traded, and idle cash earns the return of {cfg['cash']}, a Treasury bill fund. "
             f"The prices themselves are not kept here: the source's terms forbid passing them on.", "",
             "## On paper since first seen", "",
             "Out of sample: the idea had not seen these days when it was written down. The basket is the idea's own "
             "funds at its own weights, bought once and never set back. Skill is what the idea made less its usual "
             "share of the basket.", "",
             "| idea | what it is | first seen | days | net | basket | skill | daily skill t | fills | worst fall | holds now |",
             "|" + "---|" * 11]
    for r in rows:
        f = r.get("forward") or {}
        holds = ", ".join(f"{s} {w:.0%}" for s, w in sorted((r.get("holds") or {}).items())) or "cash"
        lines.append(f"| {r['idea']} | {r.get('title', '')} | {r.get('seen', '')} | {f.get('days', 0)} | {_pct(f.get('net'))} | "
                     f"{_pct(f.get('basket'))} | {_pct(f.get('skill'))} | {_num(f.get('skill_t'))} | {f.get('fills', 0)} | "
                     f"{_pct(f.get('worst'))} | {holds} |")
    lines += ["", "## On history before that", "",
              "In sample: an idea was written with this history in view, so it can show that an idea has nothing and "
              "never that it has something. Sharpe is the yearly return over cash for each unit of risk.", "",
              "| idea | from | years | net a year | Sharpe | worst fall | in the market | fills a year | costs a year | "
              "basket a year | basket Sharpe | basket worst fall | net a year at double costs |", "|" + "---|" * 13]
    for r in rows:
        h = r.get("history")
        if not h:
            lines.append(f"| {r['idea']} | {r.get('began') or 'not begun'} |" + " |" * 11)
            continue
        lines.append(f"| {r['idea']} | {r['began']} | {h['days'] / TRADING_DAYS:.1f} | {_pct(h['a_year'])} | {_num(h['sharpe'], '.2f')} | "
                     f"{_pct(h['worst'])} | {_pct(h['expo'], signed=False, digits=0)} | {h['fills_a_year']:.1f} | "
                     f"{_pct(h['cost_a_year'], signed=False, digits=2)} | {_pct(h['basket_a_year'])} | {_num(h['basket_sharpe'], '.2f')} | "
                     f"{_pct(h['basket_worst'])} | {_pct(r.get('double'))} |")
    for r in rows:
        if r.get("years"):
            lines += ["", f"{r['idea']} by year, the idea then its basket: " +
                      "; ".join(f"{y} {_pct(a, digits=0)} {_pct(b, digits=0)}" for y, a, b in r["years"]) + "."]
        if r.get("neighbours"):
            lines += ["", f"{r['idea']} at lookbacks either side of its own (net a year, Sharpe, worst fall): " +
                      "; ".join(f"{d} days {_pct(a)} {_num(s, '.2f')} {_pct(w, digits=0)}" for d, a, s, w in r["neighbours"]) + "."]
    lines += ["", "## What was read", "", "| fund | what it holds | first bar | last bar | days | days with no bar |", "|" + "---|" * 6]
    for sym, info in read_funds.items():
        lines.append(f"| {sym} | {info.get('name', '')} | {info.get('first', '')} | {info.get('last', '')} | {info.get('days', 0)} | {info.get('no_bar', 0)} |")
    if problems:
        lines += ["", "## Not read", ""] + [f"- {p}" for p in problems]
    return "\n".join(lines) + "\n"


# --- the job -----------------------------------------------------------------------------------------------

def collect(token: str, source=tiingo_daily, now: float | None = None) -> tuple[int, str]:
    """Ask for every fund, replay every idea, and write the page, the status and the days first seen. Returns
    the exit status (1 when something could not be read) and the page."""
    now = time.time() if now is None else now
    made = datetime.fromtimestamp(now, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    cfg = load_config()
    problems: list[str] = []
    frames, wanted = {}, list(cfg["funds"]) + ([cfg["cash"]] if cfg["cash"] not in cfg["funds"] else [])
    for sym in wanted:
        df, note = source(sym, cfg["history_start"], token)
        if df is None:
            problems.append(f"FAILED: {sym} could not be read ({note})")
        else:
            frames[sym] = df
    out = state_dir()
    status = {"version": VERSION, "ran": int(now), "ran_utc": made, "source": str(cfg["source"]), "funds": {}, "ideas": []}
    if len([s for s in frames if s in cfg["funds"]]) < 2:
        problems.append("FAILED: fewer than two funds could be read, so no idea was replayed")
        text = page(cfg, None, [], {}, problems, made)
        _write(out, text, {**status, "ok": False, "failed": problems}, None)
        return 1, text
    if cfg["cash"] not in frames:
        problems.append(f"FAILED: the cash fund {cfg['cash']} could not be read, so idle cash earned nothing in this reading")
    panel = build_panel(frames, cfg["cash"])
    newest = panel["dates"][-1]
    today = newest.strftime("%Y-%m-%d")
    age = (datetime.fromtimestamp(now, timezone.utc).date() - newest.date()).days
    if age > STALE_DAYS:
        problems.append(f"STALE: the newest bar is {today}, {age} days before this run")
    read_funds = {}
    for sym in wanted:
        if sym not in frames:
            continue
        last = panel["dates"][panel["last"][sym]]
        read_funds[sym] = {"name": (cfg["funds"].get(sym) or {}).get("name", "cash: Treasury bills" if sym == cfg["cash"] else ""),
                           "first": panel["dates"][panel["first"][sym]].strftime("%Y-%m-%d"), "last": last.strftime("%Y-%m-%d"),
                           "days": int(panel["last"][sym] - panel["first"][sym] + 1), "no_bar": panel["no_bar"][sym]}
        if (newest - last).days > STALE_DAYS:
            problems.append(f"FAILED: {sym} ends on {last.strftime('%Y-%m-%d')}, {(newest - last).days} days before the others")
    found, bad = ideas()
    problems += bad
    seen_path = out / "seen.json"
    seen = json.loads(seen_path.read_text(encoding="utf-8")) if seen_path.exists() else {}
    seen = stamp(seen, found, today)
    rows = []
    for name, idea in found:
        row = {"idea": name, "title": str(idea.get("title", "")), "seen": seen[name]["seen"]}
        missing = [s for s in idea_weights(idea) if s not in frames or s not in cfg["funds"]]
        small = [s for s, w in idea_weights(idea).items() if 0 < w < float(cfg["rebalance_threshold"])]
        if missing:
            problems.append(f"FAILED: {name} names {', '.join(missing)}, which could not be read or is not in configs/funds.yaml")
        elif small:
            problems.append(f"FAILED: {name} gives {', '.join(small)} a weight under the band of "
                            f"{float(cfg['rebalance_threshold']):g}, which the engine would never buy")
        else:
            try:
                row.update(study(panel, idea, cfg, seen[name]["seen"]))
            except Exception as e:  # noqa: BLE001 - one idea that cannot be replayed stops no other
                problems.append(f"FAILED: {name} could not be replayed ({type(e).__name__}: {str(e)[:160]})")
        rows.append(row)
    text = page(cfg, panel, rows, read_funds, problems, made)
    failed = [p for p in problems if p.startswith("FAILED")]
    _write(out, text, {**status, "ok": not failed, "failed": problems, "newest_bar": today, "funds": read_funds,
                       "ideas": [name for name, _ in found]}, seen)
    return (1 if failed else 0), text


def _write(out: Path, text: str, status: dict, seen: dict | None) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "README.md").write_text(text, encoding="utf-8")
    (out / "status.json").write_text(json.dumps(status, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    if seen is not None:
        (out / "seen.json").write_text(json.dumps(seen, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="The funds lane: ideas on daily bars of funds, on paper from the day first seen.")
    ap.add_argument("--collect", action="store_true", help="the job's: ask the source, replay, and write state/funds")
    args = ap.parse_args(argv)
    if not args.collect:
        path = state_dir() / "README.md"
        if path.exists():
            print(path.read_text(encoding="utf-8"), end="")
        else:
            print("The funds lane has not run yet: it waits for the data key (README.md says how to add one).")
        return 0
    token = os.environ.get(KEY_NAME, "").strip()
    if not token:
        print(f"SETTING NOT USED: no {KEY_NAME} among this job's secrets, so the funds lane read nothing and wrote nothing")
        return 0
    try:
        status, text = collect(token)
    except Exception as e:  # noqa: BLE001 - the job says why and goes red; it never prints the key
        print(f"FAILED: the funds lane stopped ({type(e).__name__}: {str(e)[:200]})")
        return 1
    print(text, end="")
    return status


if __name__ == "__main__":
    sys.exit(main())
