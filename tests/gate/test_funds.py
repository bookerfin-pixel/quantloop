"""PROTECTED. The funds lane (bot/funds.py): ideas on daily bars of funds, on paper from the day first seen.

What these hold: a decision on a close is filled at the next open and pays its cost; nothing later than the
day of a decision reaches it; a holding is set back only at the band and always let go in full; idle cash
earns the cash fund; the days since an idea was first seen are read apart from the days before; the day
first seen cannot be moved back; the job keeps no price; the key is sent in a header and printed nowhere;
and the lane is apart from the hourly loop."""
import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from bot import funds, funds_strategy

REPO = Path(__file__).resolve().parents[2]
COST = 0.0005


def cfg(*symbols, cash="BIL", cost=5, band=0.05) -> dict:
    return {"source": "tiingo", "history_start": "2005-01-03", "cost_bps_per_side": cost, "rebalance_threshold": band,
            "cash": cash, "funds": {s: {"name": f"fund {s}"} for s in symbols}}


def frame(closes, opens=None, start="2024-01-01") -> pd.DataFrame:
    closes = [float(c) for c in closes]
    opens = [closes[0]] + closes[:-1] if opens is None else [float(o) for o in opens]
    return pd.DataFrame({"date": pd.bdate_range(start, periods=len(closes)), "open": opens, "close": closes})


def mix(**weights) -> dict:
    return {"idea": "X", "strategy": "fund_mix", "params": {"weights": dict(weights)}}


def trend(days, **weights) -> dict:
    return {"idea": "X", "strategy": "fund_trend", "params": {"weights": dict(weights), "lookback_days": days}}


def walk(n, seed, drift=0.0004, vol=0.01, start="2022-01-03") -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    c = 100.0 * np.exp(np.cumsum(rng.normal(drift, vol, n)))
    o = np.r_[c[0], c[:-1]] * np.exp(rng.normal(0, 0.002, n))
    return pd.DataFrame({"date": pd.bdate_range(start, periods=n), "open": o, "close": c})


# --- the engine ------------------------------------------------------------------------------------

def test_a_decision_on_a_close_is_filled_at_the_next_open_and_pays_its_cost():
    panel = funds.build_panel({"AAA": frame([100, 100, 110, 110], opens=[100, 100, 105, 110]), "BBB": frame([50] * 4)})
    run = funds.replay(panel, mix(AAA=1.0), cfg("AAA", "BBB"))
    assert run["began"] == 1 and math.isnan(run["eq"][0]) and run["eq"][1] == 1.0   # two bars to decide on; nothing held yet
    bought = 1.0 / (1.0 + COST)                                                   # all the cash, less the cost of the fill
    assert run["eq"][2] == pytest.approx(bought / 105.0 * 110.0)                  # at the open of 105, not the close of 110
    assert list(run["fills"]) == [0, 0, 1, 0]
    assert run["paid"][2] == pytest.approx(bought * COST) and run["paid"].sum() == pytest.approx(run["paid"][2])
    assert run["basket"][2] == pytest.approx(110.0 / 105.0)                       # the basket: the same open, no cost
    assert run["expo"][2] == pytest.approx(1.0) and run["weights"]["AAA"] == pytest.approx(1.0)


def test_a_holding_is_set_back_only_once_it_is_the_band_from_its_target():
    closes = [100, 100, 100, 108, 108, 130, 130, 130]
    panel = funds.build_panel({"AAA": frame(closes), "BBB": frame([50] * 8)})
    run = funds.replay(panel, mix(AAA=0.5), cfg("AAA", "BBB"))
    assert list(run["fills"]) == [0, 0, 1, 0, 0, 0, 1, 0]          # bought; 51.9% is inside the band; 56.5% is not
    assert run["expo"][4] == pytest.approx(0.54 / (0.49975 + 0.54))
    assert run["expo"][6] == pytest.approx(0.5, abs=0.001)


def test_a_position_is_let_go_in_full_even_when_it_is_smaller_than_the_band():
    closes = [100, 101, 102, 103, 104, 50, 49, 48]
    panel = funds.build_panel({"AAA": frame(closes), "BBB": frame([50] * 8)})
    run = funds.replay(panel, trend(2, AAA=0.08), cfg("AAA", "BBB"))
    assert run["began"] == 2 and run["fills"][3] == 1
    assert 0 < run["expo"][5] < 0.05                                 # after the fall it is under the band
    assert run["fills"][6] == 1 and run["expo"][6] == 0.0 and run["weights"]["AAA"] == 0.0


def test_nothing_later_than_the_day_of_a_decision_reaches_it():
    frames = {s: walk(300, i) for i, s in enumerate(("AAA", "BBB", "CCC"))}
    idea = trend(20, AAA=0.33, BBB=0.33, CCC=0.33)
    before = funds.replay(funds.build_panel(frames), idea, cfg("AAA", "BBB", "CCC"))
    later = {s: df.copy() for s, df in frames.items()}
    later["AAA"].loc[200:, ["open", "close"]] *= 3.0                  # day 200 and after are another world
    later["CCC"].loc[200:, ["open", "close"]] *= 0.2
    after = funds.replay(funds.build_panel(later), idea, cfg("AAA", "BBB", "CCC"))
    for key in ("eq", "basket", "expo", "fills", "paid"):
        np.testing.assert_array_equal(before[key][:200], after[key][:200])
    assert not np.array_equal(before["eq"][200:], after["eq"][200:])


def test_idle_cash_earns_the_cash_fund():
    bills = frame([100 * 1.01 ** i for i in range(6)])
    panel = funds.build_panel({"AAA": frame([100] * 6), "BBB": frame([50] * 6), "BIL": bills}, "BIL")
    run = funds.replay(panel, mix(AAA=0.5), cfg("AAA", "BBB"))
    assert run["eq"][2] == pytest.approx(1.01 - 0.505 * COST)           # a day's interest on all of it, then half is bought
    idle = 1.01 - 0.505 * (1 + COST)
    assert run["eq"][3] == pytest.approx(idle * 1.01 + 0.505)
    none = funds.replay(funds.build_panel({"AAA": frame([100] * 6), "BBB": frame([50] * 6)}), mix(AAA=0.5), cfg("AAA", "BBB"))
    assert none["eq"][3] == pytest.approx(1.0 - 0.5 * COST)            # with no cash fund, cash earns nothing


def test_an_account_begins_the_first_day_its_rule_can_decide_for_every_fund_it_names():
    late = frame([50] * 5, start="2024-01-08")                         # its first bar is the sixth day
    panel = funds.build_panel({"AAA": frame([100] * 10), "BBB": late})
    assert funds.replay(panel, mix(AAA=0.5, BBB=0.5), cfg("AAA", "BBB"))["began"] == 6
    assert funds.replay(panel, mix(AAA=0.5), cfg("AAA", "BBB"))["began"] == 1
    never = funds.replay(panel, trend(50, AAA=0.5), cfg("AAA", "BBB"))
    assert never["began"] is None and np.isnan(never["eq"]).all() and never["weights"] == {}


def test_a_book_that_asks_for_more_than_the_account_is_scaled_and_never_borrows():
    panel = funds.build_panel({"AAA": frame([100] * 6), "BBB": frame([50] * 6)})
    run = funds.replay(panel, mix(AAA=0.8, BBB=0.8), cfg("AAA", "BBB"))
    assert run["weights"]["AAA"] == pytest.approx(0.5, abs=0.001) and run["weights"]["BBB"] == pytest.approx(0.5, abs=0.001)
    assert run["expo"][-1] <= 1.0 + 1e-12 and run["expo"][-1] > 0.99      # the second buy is cut to the cash that is left
    assert run["basket"][-1] == pytest.approx(1.0)                      # its basket is the same book, scaled the same


def test_the_basket_is_bought_once_and_never_set_back():
    rising = [100, 100, 100, 120, 150, 200, 200]
    panel = funds.build_panel({"AAA": frame(rising), "BBB": frame([50] * 7)})
    run = funds.replay(panel, mix(AAA=0.5, BBB=0.5), cfg("AAA", "BBB"))
    assert run["basket"][-1] == pytest.approx(0.5 * 2.0 + 0.5)          # it let the winner run
    assert run["fills"][3:].sum() >= 2 and run["eq"][-1] < run["basket"][-1]   # the mix sold some of it on the way up


def test_a_day_with_no_bar_carries_the_last_close_and_is_counted():
    a = frame([100, 101, 102, 103, 104])
    b = frame([50, 51, 52, 53, 54]).drop(index=2).reset_index(drop=True)
    panel = funds.build_panel({"AAA": a, "BBB": b})
    assert panel["no_bar"] == {"AAA": 0, "BBB": 1}
    assert list(panel["close"]["BBB"]) == [50, 51, 51, 53, 54] and panel["open"]["BBB"][2] == 51


# --- reading a stretch ---------------------------------------------------------------------------------

def test_a_stretch_is_read_as_net_basket_and_skill_at_the_usual_share():
    frames = {s: walk(400, i + 10) for i, s in enumerate(("AAA", "BBB", "CCC"))}
    panel = funds.build_panel(frames)
    run = funds.replay(panel, trend(30, AAA=0.33, BBB=0.33, CCC=0.33), cfg("AAA", "BBB", "CCC"))
    lo, hi = run["began"] + 10, 380
    r = funds.read(run, panel, lo, hi)
    assert r["days"] == hi - lo
    assert r["net"] == pytest.approx(run["eq"][hi] / run["eq"][lo] - 1)
    assert r["basket"] == pytest.approx(run["basket"][hi] / run["basket"][lo] - 1)
    assert r["expo"] == pytest.approx(run["expo"][lo: hi + 1].mean()) and r["usual"] == r["expo"]
    assert r["skill"] == pytest.approx(r["net"] - r["expo"] * r["basket"])
    assert r["fills"] == run["fills"][lo + 1: hi + 1].sum() and r["cost"] == pytest.approx(run["paid"][lo + 1: hi + 1].sum())
    assert r["worst"] <= 0 and r["basket_worst"] <= 0 and math.isfinite(r["sharpe"]) and math.isfinite(r["skill_t"])
    half = funds.read(run, panel, lo, hi, usual=0.5)
    assert half["skill"] == pytest.approx(r["net"] - 0.5 * r["basket"]) and half["usual"] == 0.5
    assert funds.read(run, panel, hi, hi)["days"] == 0


def test_each_calendar_year_of_a_stretch_is_read_from_the_close_before_it():
    frames = {"AAA": walk(400, 3, start="2023-06-01"), "BBB": walk(400, 4, start="2023-06-01")}
    panel = funds.build_panel(frames)
    run = funds.replay(panel, mix(AAA=0.5, BBB=0.5), cfg("AAA", "BBB"))
    years = funds.by_year(run, panel, run["began"], 399)
    assert [y for y, _, _ in years] == [2023, 2024]
    dates = panel["dates"]
    last_2023 = max(i for i in range(400) if dates[i].year == 2023)
    assert years[0][1] == pytest.approx(run["eq"][last_2023] / run["eq"][run["began"]] - 1)
    assert years[1][1] == pytest.approx(run["eq"][399] / run["eq"][last_2023] - 1)
    assert years[1][2] == pytest.approx(run["basket"][399] / run["basket"][last_2023] - 1)


def test_the_days_since_an_idea_was_first_seen_are_read_apart_from_the_days_before():
    frames = {s: walk(500, i + 20) for i, s in enumerate(("AAA", "BBB", "CCC"))}
    panel = funds.build_panel(frames)
    idea = trend(40, AAA=0.33, BBB=0.33, CCC=0.33)
    seen = panel["dates"][400].strftime("%Y-%m-%d")
    row = funds.study(panel, idea, cfg("AAA", "BBB", "CCC"), seen)
    began = int(np.searchsorted(panel["dates"].values, np.datetime64(row["began"])))
    assert row["history"]["days"] == 400 - began and row["forward"]["days"] == 99
    assert row["forward"]["usual"] == pytest.approx(row["history"]["expo"])       # the forward skill leans on the usual share
    assert row["double"] < row["history"]["a_year"]                               # double costs cost something
    assert [d for d, *_ in row["neighbours"]] == [20, 30, 60]
    assert sum(1 for y, _, _ in row["years"]) >= 2
    today = funds.study(panel, idea, cfg("AAA", "BBB", "CCC"), panel["dates"][-1].strftime("%Y-%m-%d"))
    assert today["forward"] is None and today["history"]["days"] == 499 - began    # seen today: nothing is out of sample yet
    plain = funds.study(panel, mix(AAA=0.5, BBB=0.5), cfg("AAA", "BBB", "CCC"), seen)
    assert plain["neighbours"] == [] and plain["history"]["expo"] > 0.95


# --- asking the source ------------------------------------------------------------------------------------

ROWS = [{"date": "2024-01-02T00:00:00.000Z", "close": 470.0, "high": 473.0, "low": 468.0, "open": 472.0, "volume": 1,
         "adjClose": 462.5, "adjHigh": 465.4, "adjLow": 460.5, "adjOpen": 464.4, "adjVolume": 1, "divCash": 0.0, "splitFactor": 1.0},
        {"date": "2024-01-03T00:00:00.000Z", "close": 468.0, "high": 471.0, "low": 466.0, "open": 469.0, "volume": 1,
         "adjClose": 460.5, "adjHigh": 463.4, "adjLow": 458.5, "adjOpen": 461.5, "adjVolume": 1, "divCash": 0.0, "splitFactor": 1.0}]


CSV = ("date,close,high,low,open,volume,adjClose,adjHigh,adjLow,adjOpen,adjVolume,divCash,splitFactor\n"
       "2024-01-03,468.0,471.0,466.0,469.0,1,460.5,463.4,458.5,461.5,1,0.0,1.0\n"
       "2024-01-02,470.0,473.0,468.0,472.0,1,462.5,465.4,460.5,464.4,1,0.0,1.0\n")


@pytest.mark.parametrize("raw", [json.dumps(list(reversed(ROWS)) + [ROWS[0]]).encode(), CSV.encode(), ("\n" + CSV.replace("\n", "\r\n")).encode()])
def test_the_sources_answer_is_read_as_adjusted_bars_oldest_first(raw):
    df, note = funds.parse_rows(raw)                                                       # CSV or JSON, by column name
    assert note == "" and list(df.columns) == ["date", "open", "close"]
    assert list(df["close"]) == [462.5, 460.5] and list(df["open"]) == [464.4, 461.5]     # the adjusted ones, not the raw
    assert list(df["date"].dt.strftime("%Y-%m-%d")) == ["2024-01-02", "2024-01-03"]


@pytest.mark.parametrize("raw, why", [
    (b"<html>busy</html>", "neither CSV nor JSON"), (b'{"detail": "Not found."}', "neither CSV nor JSON"), (b"[1, 2", "neither CSV nor JSON"),
    (b"\xff\xfe", "not text"), (b"", "neither CSV nor JSON"), (json.dumps(ROWS[:1]).encode(), "fewer than two days"),
    (CSV.splitlines()[0].encode(), "fewer than two days"), (CSV.replace("460.5", "-1").encode(), "not a positive number"),
    (CSV.replace("adjOpen", "open2").encode(), "no date or no adjusted"), (b"date,close\n2024-01-02,1\n2024-01-03,2\n", "neither CSV nor JSON"),
    (json.dumps([ROWS[0], {"date": "2024-01-03"}]).encode(), "no date or no adjusted"),
    (json.dumps([ROWS[0], {**ROWS[1], "adjClose": 0}]).encode(), "not a positive number"),
    (json.dumps([ROWS[0], {**ROWS[1], "adjOpen": "NaN"}]).encode(), "not a positive number"),
    (json.dumps([ROWS[0], {**ROWS[1], "date": "yesterday"}]).encode(), "no date or no adjusted"),
    (json.dumps([ROWS[0], "x"]).encode(), "not a record")])
def test_an_answer_that_cannot_be_trusted_is_refused_with_its_reason(raw, why):
    df, note = funds.parse_rows(raw)
    assert df is None and why in note


def test_the_key_goes_in_the_header_and_nowhere_else():
    asked = {}

    forms = []

    def get(url, params, headers):
        asked.update(url=url, params=params, headers=headers)
        forms.append(params["format"])
        if params["format"] == "csv":                                  # a CSV answer that cannot be read...
            return 200, b"<html>not what was asked for</html>", ""
        return 200, json.dumps([{k.lower(): v for k, v in r.items()} for r in ROWS]).encode(), ""
    df, note = funds.tiingo_daily("SPY", "2005-01-03", "KEY-123", get=get)
    assert note == "" and len(df) == 2 and forms == ["csv", "json"]    # ...is asked for once more as JSON, names in any case
    forms.clear()
    assert funds.tiingo_daily("SPY", "2005-01-03", "KEY-123", get=lambda u, p, h: (forms.append(p["format"]), (200, CSV.encode(), ""))[1])[1] == ""
    assert forms == ["csv"]                                            # a CSV answer that reads is asked for once
    both = funds.tiingo_daily("SPY", "2005-01-03", "KEY-123", get=lambda u, p, h: (200, b"nonsense", ""))
    assert both[0] is None and both[1] == "the answer is neither CSV nor JSON"
    assert asked["url"] == "https://api.tiingo.com/tiingo/daily/spy/prices"
    assert asked["params"] == {"startDate": "2005-01-03", "format": "json", "resampleFreq": "daily"}       # the second ask: see below
    assert asked["headers"]["Authorization"] == "Token KEY-123"
    assert "KEY-123" not in asked["url"] and "KEY-123" not in json.dumps(asked["params"])
    for status, why in ((404, "does not know this fund"), (401, "refused the key"), (403, "refused the key"), (429, "http 429"), (None, "no answer")):
        df, note = funds.tiingo_daily("SPY", "2005-01-03", "KEY-123", get=lambda *a, s=status: (s, b"", "" if s in (404, 401, 403) else (f"http {s}" if s else "no answer")))
        assert df is None and why in note and "KEY-123" not in note


def test_a_request_that_fails_is_a_note_that_never_holds_the_key(monkeypatch):
    monkeypatch.setattr(funds, "_sleep", lambda s: None)

    def boom(url, params=None, headers=None, timeout=None):
        raise ConnectionError(f"could not reach {url} with {headers}")
    monkeypatch.setattr(funds.requests, "get", boom)
    status, raw, note = funds.http_get("https://example.invalid", {}, {"Authorization": "Token KEY-123"})
    assert status is None and raw == b"" and note == "ConnectionError" and "KEY-123" not in note


# --- the job ------------------------------------------------------------------------------------------------

@pytest.fixture
def lane(tmp_path, monkeypatch):
    """A lane of its own: three funds and the cash fund, two ideas, and a source that answers from memory."""
    (tmp_path / "configs" / "funds").mkdir(parents=True)
    conf = tmp_path / "configs" / "funds.yaml"
    conf.write_text(yaml.safe_dump(cfg("AAA", "BBB", "CCC")), encoding="utf-8")
    ideas = tmp_path / "configs" / "funds"
    (ideas / "F1.yaml").write_text(yaml.safe_dump({"idea": "F1", "title": "trend", **{k: v for k, v in trend(40, AAA=0.33, BBB=0.33, CCC=0.33).items() if k != "idea"}}), encoding="utf-8")
    (ideas / "F2.yaml").write_text(yaml.safe_dump({"idea": "F2", "title": "mix", **{k: v for k, v in mix(AAA=0.5, BBB=0.5).items() if k != "idea"}}), encoding="utf-8")
    monkeypatch.setattr(funds, "config_path", lambda: conf)
    monkeypatch.setattr(funds, "ideas_dir", lambda: ideas)
    monkeypatch.setattr(funds, "state_dir", lambda: tmp_path / "state" / "funds")
    frames = {s: walk(300, i + 40, start="2025-01-01") for i, s in enumerate(("AAA", "BBB", "CCC"))}
    frames["BIL"] = walk(300, 99, drift=0.00015, vol=0.00002, start="2025-01-01")
    asked = []

    def source(symbol, start, token):
        asked.append((symbol, start, token))
        return (frames[symbol].copy(), "") if symbol in frames else (None, "the source does not know this fund")
    now = (frames["AAA"]["date"].iloc[-1] + pd.Timedelta(hours=30)).timestamp()
    return {"root": tmp_path, "frames": frames, "source": source, "asked": asked, "now": now, "ideas": ideas, "state": tmp_path / "state" / "funds"}


def test_the_job_writes_the_page_the_status_and_the_days_first_seen_and_no_price(lane):
    status, text = funds.collect("KEY-123", source=lane["source"], now=lane["now"])
    assert status == 0, text
    assert [a[0] for a in lane["asked"]] == ["AAA", "BBB", "CCC", "BIL"] and {a[1] for a in lane["asked"]} == {"2005-01-03"}
    assert sorted(p.name for p in lane["state"].iterdir()) == ["README.md", "seen.json", "status.json"]
    newest = lane["frames"]["AAA"]["date"].iloc[-1].strftime("%Y-%m-%d")
    seen = json.loads((lane["state"] / "seen.json").read_text())
    assert {k: v["seen"] for k, v in seen.items()} == {"F1": newest, "F2": newest}
    st = json.loads((lane["state"] / "status.json").read_text())
    assert st["ok"] is True and st["failed"] == [] and st["newest_bar"] == newest and st["ideas"] == ["F1", "F2"]
    assert st["funds"]["AAA"]["days"] == 300 and st["funds"]["BIL"]["no_bar"] == 0
    page = (lane["state"] / "README.md").read_text()
    assert page == text and "## On paper since first seen" in page and "## On history before that" in page
    assert "| F1 | trend | " + newest + " | 0 |" in page and "## Not read" not in page
    everything = page + json.dumps(st) + json.dumps(seen)
    for df in lane["frames"].values():                                  # no price of any day is kept, to any precision
        for value in list(df["close"].iloc[-5:]) + list(df["open"].iloc[-5:]) + list(df["close"].iloc[:5]):
            assert f"{value:.2f}" not in everything and f"{value:.4f}" not in everything
    assert "KEY-123" not in everything


def test_the_day_first_seen_cannot_be_moved_back_and_a_changed_idea_is_seen_anew(lane):
    funds.collect("k", source=lane["source"], now=lane["now"])
    first = lane["frames"]["AAA"]["date"].iloc[-1]
    for s in lane["frames"]:                                            # thirty more days arrive
        more = walk(330, {"AAA": 40, "BBB": 41, "CCC": 42, "BIL": 99}[s], start="2025-01-01",
                    **({"drift": 0.00015, "vol": 0.00002} if s == "BIL" else {}))
        lane["frames"][s] = more
    now = (lane["frames"]["AAA"]["date"].iloc[-1] + pd.Timedelta(hours=30)).timestamp()
    status, text = funds.collect("k", source=lane["source"], now=now)
    seen = json.loads((lane["state"] / "seen.json").read_text())
    assert status == 0 and seen["F1"]["seen"] == first.strftime("%Y-%m-%d") == seen["F2"]["seen"]
    assert f"| F1 | trend | {first.strftime('%Y-%m-%d')} | 30 |" in text          # thirty days on paper, out of sample
    changed = yaml.safe_load((lane["ideas"] / "F1.yaml").read_text())
    changed["params"]["lookback_days"] = 60
    (lane["ideas"] / "F1.yaml").write_text(yaml.safe_dump(changed), encoding="utf-8")
    funds.collect("k", source=lane["source"], now=now)
    again = json.loads((lane["state"] / "seen.json").read_text())
    newest = lane["frames"]["AAA"]["date"].iloc[-1].strftime("%Y-%m-%d")
    assert again["F1"]["seen"] == newest and again["F1"]["signature"] != seen["F1"]["signature"]
    assert again["F2"] == seen["F2"]


def test_a_fund_that_cannot_be_read_is_said_and_stops_only_the_ideas_that_name_it(lane):
    del lane["frames"]["CCC"]
    status, text = funds.collect("k", source=lane["source"], now=lane["now"])
    assert status == 1
    assert "- FAILED: CCC could not be read (the source does not know this fund)" in text
    assert "- FAILED: F1 names CCC, which could not be read or is not in configs/funds.yaml" in text
    assert "| F2 | mix |" in text and re.search(r"\| F2 \| \d{4}-\d\d-\d\d \| \d", text)     # F2 was still replayed
    st = json.loads((lane["state"] / "status.json").read_text())
    assert st["ok"] is False and len(st["failed"]) == 2


def test_with_fewer_than_two_funds_nothing_is_replayed_and_the_days_first_seen_are_left_alone(lane):
    funds.collect("k", source=lane["source"], now=lane["now"])
    before = (lane["state"] / "seen.json").read_text()
    for s in ("BBB", "CCC", "BIL"):
        del lane["frames"][s]
    status, text = funds.collect("k", source=lane["source"], now=lane["now"])
    assert status == 1 and "fewer than two funds could be read" in text
    assert (lane["state"] / "seen.json").read_text() == before


def test_a_feed_that_has_stopped_a_missing_cash_fund_and_a_weight_under_the_band_are_said(lane):
    status, text = funds.collect("k", source=lane["source"], now=lane["now"] + 9 * 86400)
    assert status == 0                                                  # late is said, and is not a failure
    assert "- STALE: the newest bar is" in text and "10 days before this run" in text
    del lane["frames"]["BIL"]
    (lane["ideas"] / "F3.yaml").write_text(yaml.safe_dump({"idea": "F3", "title": "thin", "strategy": "fund_mix",
                                                           "params": {"weights": {"AAA": 0.04, "BBB": 0.5}}}), encoding="utf-8")
    (lane["ideas"] / "F4.yaml").write_text("idea: F9\nstrategy: fund_mix\nparams: {weights: {AAA: 0.5}}\n", encoding="utf-8")
    (lane["ideas"] / "F5.yaml").write_text("idea: F5\nstrategy: no_such_rule\nparams: {weights: {AAA: 0.5}}\n", encoding="utf-8")
    status, text = funds.collect("k", source=lane["source"], now=lane["now"])
    assert status == 1
    assert "FAILED: the cash fund BIL could not be read, so idle cash earned nothing in this reading" in text
    assert "FAILED: F3 gives AAA a weight under the band of 0.05, which the engine would never buy" in text
    assert "FAILED: configs/funds/F4.yaml cannot be taken (its idea 'F9' is not its file's name)" in text
    assert "FAILED: configs/funds/F5.yaml cannot be taken" in text


def test_with_no_key_the_job_says_so_and_does_nothing(lane, monkeypatch, capsys):
    monkeypatch.delenv(funds.KEY_NAME, raising=False)
    assert funds.main(["--collect"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("SETTING NOT USED: no TIINGO_API_KEY among this job's secrets") and not lane["state"].exists()
    assert funds.main([]) == 0 and "has not run yet" in capsys.readouterr().out


def test_the_job_never_prints_the_key_even_when_it_stops(lane, monkeypatch, capsys):
    monkeypatch.setenv(funds.KEY_NAME, "  KEY-123\n")

    def stopped(token, **kw):
        assert token == "KEY-123"                                       # stray spaces and line ends are taken off
        raise RuntimeError("something broke")
    monkeypatch.setattr(funds, "collect", stopped)
    assert funds.main(["--collect"]) == 1
    out = capsys.readouterr().out
    assert out.startswith("FAILED: the funds lane stopped (RuntimeError: something broke)") and "KEY-123" not in out


def test_the_plain_command_prints_the_page_and_only_reads(lane, capsys):
    funds.collect("k", source=lane["source"], now=lane["now"])
    before = {p.name: p.read_bytes() for p in lane["state"].iterdir()}
    assert funds.main([]) == 0
    assert capsys.readouterr().out == before["README.md"].decode()
    assert {p.name: p.read_bytes() for p in lane["state"].iterdir()} == before


# --- the ideas and settings on file ------------------------------------------------------------------------------

def test_the_settings_and_the_ideas_on_file_can_be_taken():
    conf = funds.load_config()
    assert conf["cash"] == "BIL" and conf["cash"] not in conf["funds"] and len(conf["funds"]) == 16
    assert conf["cost_bps_per_side"] == 5 and conf["rebalance_threshold"] == 0.05 and conf["history_start"] == "2007-06-01"
    found, problems = funds.ideas()
    # The first three are pinned below; more may stand beside them. Until 2026-12-24 this line said "exactly
    # these three", which would have failed any pull request that added a fund idea as CLAUDE.md invites.
    assert problems == [] and {"F1", "F2", "F3"} <= {name for name, _ in found}
    for name, idea in found:
        weights = funds.idea_weights(idea)
        assert set(weights) <= set(conf["funds"]), name
        assert all(w >= conf["rebalance_threshold"] for w in weights.values()), name
        assert sum(weights.values()) <= 1.0 + 1e-9 and str(idea.get("title", "")), name
    by = dict(found)
    assert funds.idea_weights(by["F2"]) == funds.idea_weights(by["F3"]) and by["F2"]["strategy"] == "fund_mix"
    assert by["F1"]["params"]["lookback_days"] == by["F3"]["params"]["lookback_days"] == 252


def test_an_idea_added_beside_the_first_three_fails_nothing(tmp_path, monkeypatch):
    """What CLAUDE.md invites the agent to do: one more file under configs/funds/. The test above has to hold
    with it there. As first written it did not, and the gate would have closed the pull request."""
    there = tmp_path / "funds"
    there.mkdir()
    for path in funds.ideas_dir().glob("*.yaml"):
        (there / path.name).write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
    (there / "F99.yaml").write_text("idea: F99\ntitle: one more\nstrategy: fund_mix\nparams: {weights: {SPY: 0.5, TLT: 0.5}}\n",
                                    encoding="utf-8")
    monkeypatch.setattr(funds, "ideas_dir", lambda: there)
    found, problems = funds.ideas()
    assert problems == [] and "F99" in [name for name, _ in found]
    test_the_settings_and_the_ideas_on_file_can_be_taken()


def test_an_ideas_signature_changes_with_its_params_and_its_rule():
    a = trend(252, AAA=0.5)
    assert funds.idea_signature(a) == funds.idea_signature(trend(252, AAA=0.5))
    assert funds.idea_signature(a) != funds.idea_signature(trend(200, AAA=0.5))
    assert funds.idea_signature(a) != funds.idea_signature({**a, "strategy": "fund_mix"})
    seen = funds.stamp({}, [("F1", a)], "2026-12-23")
    assert funds.stamp(seen, [("F1", a)], "2027-01-05") == seen                      # the same idea keeps its day
    assert funds.stamp(seen, [("F1", trend(200, AAA=0.5))], "2027-01-05")["F1"]["seen"] == "2027-01-05"
    assert funds.stamp(seen, [], "2027-01-05") == seen                               # one no longer on file keeps its line


@pytest.mark.parametrize("broken, why", [
    ({"source": "tiingo"}, "has no 'history_start'"), ({**cfg("AAA", "BBB"), "source": "yahoo"}, "does not know"),
    ({**cfg("AAA")}, "fewer than two funds"), ({**cfg("AAA", "BBB"), "rebalance_threshold": 0}, "between 0 and 1"),
    ({**cfg("AAA", "BBB"), "cost_bps_per_side": 500}, "from 0 to 100")])
def test_settings_that_cannot_be_used_stop_the_job_with_their_reason(tmp_path, monkeypatch, broken, why):
    path = tmp_path / "funds.yaml"
    path.write_text(yaml.safe_dump(broken), encoding="utf-8")
    monkeypatch.setattr(funds, "config_path", lambda: path)
    with pytest.raises(ValueError, match=why):
        funds.load_config()


# --- apart from the hourly loop --------------------------------------------------------------------------------

def test_it_is_protected_and_apart_from_the_hourly_loop():
    from gate import check_protected
    patterns = check_protected.load_patterns(REPO / "PROTECTED.txt")
    for path in ("bot/funds.py", "configs/funds.yaml", "tests/gate/test_funds.py", ".github/workflows/funds.yml", "state/funds/README.md"):
        assert any(check_protected.matches(path, p) for p in patterns), path
    for path in ("bot/funds_strategy.py", "configs/funds/F1.yaml", "tests/test_funds_strategy.py"):
        assert not any(check_protected.matches(path, p) for p in patterns), path       # the agent may add rules and ideas
    for name in ("bot/funds.py", "bot/funds_strategy.py", ".github/workflows/funds.yml", "configs/funds.yaml"):
        src = (REPO / name).read_text(encoding="utf-8")
        for pat in check_protected.FORBIDDEN:
            assert not re.search(pat, src), (name, pat)
    for module in ("__init__", "run", "promote", "report", "slot", "config", "data", "paper", "risk", "shadow",
                   "backtest", "strategy", "bench", "nursery", "widebench", "wide", "binance", "brain"):
        assert "funds" not in (REPO / "bot" / f"{module}.py").read_text(encoding="utf-8"), module
    from tests.gate import hourly_driver
    assert "funds" in hourly_driver.WATCHED               # a strategy that opened state/funds would be seen doing it


def test_a_fund_rule_reads_no_file(tmp_path, monkeypatch):
    from tests.gate import hourly_driver
    frames = {s: walk(300, i).rename(columns=str) for i, s in enumerate(("AAA", "BBB"))}
    (tmp_path / "state" / "funds").mkdir(parents=True)
    (tmp_path / "state" / "funds" / "README.md").write_text("bait", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    with hourly_driver.watching() as seen:
        for name in sorted(funds_strategy.FUND_STRATEGIES):
            fn = funds_strategy.get(name)
            fn(frames, {"weights": {"AAA": 0.5, "BBB": 0.5}, "lookback_days": 100}, {"AAA": 0.0, "BBB": 0.0})
    assert seen == []


def test_the_job_commits_only_state_funds_under_the_benchs_word_and_gets_the_key_by_name():
    job = (REPO / ".github" / "workflows" / "funds.yml").read_text(encoding="utf-8")
    wf = yaml.safe_load(job)
    assert "python -m bot.funds --collect" in job and "git add -A state/funds" in job
    assert 'git commit -q -m "bench: funds $(date -u +%Y-%m-%d)"' in job
    assert "TIINGO_API_KEY: ${{ secrets.TIINGO_API_KEY }}" in job and job.count("secrets.") == 1
    assert wf["permissions"] == {"contents": "write"} and wf["concurrency"]["group"] == "funds"
    steps = wf["jobs"]["read"]["steps"]
    keyed = [s for s in steps if "env" in s]
    assert len(keyed) == 1 and keyed[0]["run"].strip() == "python -m bot.funds --collect"      # the key reaches one step only
    assert "state/funds" in job and "git add -A ." not in job and "git add -A\n" not in job
