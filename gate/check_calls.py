"""Gate 5: the brain's calls and events are only ever added to, each in the fixed form the scorer reads.

brain/calls.csv holds the daily agent's calls: what will be true of BTC, ETH or one of the regime markers on a
given day, with the chance it gives that. brain/events.csv holds the events it read in the day's headlines. A call
teaches something only if it was written before its outcome and never touched after, so a pull request may add
lines at the end of either file and change nothing already there; git's commit time then proves when each was
made. The new lines are checked against the form (bot/brain.py grades them). Run from the PR checkout:

    python <base>/gate/check_calls.py --base origin/main --head HEAD
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone

CALLS = "brain/calls.csv"
EVENTS = "brain/events.csv"
CALLS_HEADER = ["id", "made", "subject", "test", "level", "by", "p", "why"]
EVENTS_HEADER = ["day", "kind", "note", "source"]
PRICES = ("BTC", "ETH")
MARKERS = tuple(f"m{i}" for i in range(1, 9))
PRICE_TESTS = ("above", "below")
MARKER_TESTS = ("lower", "turn", "neither")
KINDS = ("fed", "inflation", "jobs", "etf_flows", "hack", "listing", "regulation", "ai", "macro", "other")
MAX_CALLS = 10          # new calls a pull request may add
MAX_EVENTS = 20         # new events a pull request may add
WHY_CHARS = 300
NOTE_CHARS = 200
SOURCE_CHARS = 40
HORIZON_DAYS = 366
EVENT_DAYS_BACK = 7


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def at(rev: str, path: str) -> str | None:
    """The file as it is at a revision, or None when it is not there."""
    try:
        return git("show", f"{rev}:{path}")
    except subprocess.CalledProcessError:
        return None


def _lines(text: str) -> list[str]:
    return [ln.rstrip("\r") for ln in text.split("\n")]


def _day(text: str) -> date | None:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text or ""):
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def appended(path: str, header: list[str], base: str | None, head: str | None) -> tuple[list[dict], list[str]]:
    """The rows a change adds at the end of a file, and what is wrong with the change as a whole: anything but
    lines added after the last one is refused."""
    if head is None:
        return [], [f"{path} was removed"] if base is not None else []
    head_lines = _lines(head)
    if head_lines[0] != ",".join(header):
        return [], [f"{path}: its first line must be exactly {','.join(header)}"]
    if base is not None:
        base_lines = [ln for ln in _lines(base)]
        while base_lines and base_lines[-1] == "":
            base_lines.pop()
        if head_lines[:len(base_lines)] != base_lines:
            return [], [f"{path}: a line already there was changed or removed; lines may only be added at the end"]
        new = [ln for ln in head_lines[len(base_lines):] if ln != ""]
    else:
        new = [ln for ln in head_lines[1:] if ln != ""]
    rows, problems = [], []
    for ln in new:
        got = next(csv.reader(io.StringIO(ln)), [])
        if len(got) != len(header):
            problems.append(f"{path}: {len(got)} fields where {len(header)} belong: {ln[:80]}")
            continue
        rows.append(dict(zip(header, got)))
    return rows, problems


def call_problems(rows: list[dict], last_id: int, today: date) -> list[str]:
    out = []
    if len(rows) > MAX_CALLS:
        out.append(f"{len(rows)} new calls in one pull request; at most {MAX_CALLS}")
    want = last_id
    for r in rows:
        name = r["id"] or "(no id)"
        want += 1
        if r["id"] != f"C{want}":
            out.append(f"{name}: the next id is C{want}")
        made, by = _day(r["made"]), _day(r["by"])
        if made is None or not today - timedelta(days=1) <= made <= today:
            out.append(f"{name}: made must be today or yesterday (UTC), as YYYY-MM-DD, not {r['made']!r}")
        if by is None or (made is not None and not made < by <= made + timedelta(days=HORIZON_DAYS)):
            out.append(f"{name}: by must be a day after made and within {HORIZON_DAYS} days of it, not {r['by']!r}")
        if r["subject"] in PRICES:
            if r["test"] not in PRICE_TESTS:
                out.append(f"{name}: a call on {r['subject']} tests {' or '.join(PRICE_TESTS)}, not {r['test']!r}")
            try:
                if not float(r["level"]) > 0:
                    raise ValueError
            except ValueError:
                out.append(f"{name}: a call on a price needs a level above nothing, not {r['level']!r}")
        elif r["subject"] in MARKERS:
            if r["test"] not in MARKER_TESTS:
                out.append(f"{name}: a call on a marker tests {', '.join(MARKER_TESTS)}, not {r['test']!r}")
            if r["level"] != "":
                out.append(f"{name}: a call on a marker has no level")
        else:
            out.append(f"{name}: subject must be one of {', '.join(PRICES + MARKERS)}, not {r['subject']!r}")
        try:
            p = float(r["p"])
            if not 0.01 <= p <= 0.99 or not re.fullmatch(r"0?\.\d{1,2}", r["p"]):
                raise ValueError
        except ValueError:
            out.append(f"{name}: p is a chance from 0.01 to 0.99 in two decimals at most, not {r['p']!r}")
        if not r["why"].strip() or len(r["why"]) > WHY_CHARS:
            out.append(f"{name}: why is one line of reason, under {WHY_CHARS} characters")
    return out


def event_problems(rows: list[dict], today: date) -> list[str]:
    out = []
    if len(rows) > MAX_EVENTS:
        out.append(f"{len(rows)} new events in one pull request; at most {MAX_EVENTS}")
    for r in rows:
        day = _day(r["day"])
        name = f"event {r['day']} {r['kind']}"
        if day is None or not today - timedelta(days=EVENT_DAYS_BACK) <= day <= today:
            out.append(f"{name}: day must be within the last {EVENT_DAYS_BACK} days (UTC), as YYYY-MM-DD")
        if r["kind"] not in KINDS:
            out.append(f"{name}: kind must be one of {', '.join(KINDS)}")
        if not r["note"].strip() or len(r["note"]) > NOTE_CHARS:
            out.append(f"{name}: note is one line in your own words, under {NOTE_CHARS} characters")
        if not r["source"].strip() or len(r["source"]) > SOURCE_CHARS:
            out.append(f"{name}: source names the feed, under {SOURCE_CHARS} characters")
    return out


def last_call_id(text: str | None) -> int:
    best = 0
    for r in csv.DictReader(io.StringIO(text or "")):
        m = re.fullmatch(r"C(\d+)", r.get("id") or "")
        if m:
            best = max(best, int(m.group(1)))
    return best


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--head", default="HEAD")
    ap.add_argument("--today", help="the UTC day to judge made and event days by (default: today)")
    args = ap.parse_args(argv)
    today = date.fromisoformat(args.today) if args.today else datetime.now(timezone.utc).date()
    merge_base = git("merge-base", args.base, args.head).strip()
    changed = set(git("diff", "--name-only", merge_base, args.head).split())
    if CALLS not in changed and EVENTS not in changed:
        print("no brain calls or events changed; calls check not required")
        return 0
    problems = []
    base_calls, head_calls = at(merge_base, CALLS), at(args.head, CALLS)
    calls, wrong = appended(CALLS, CALLS_HEADER, base_calls, head_calls)
    problems += wrong + call_problems(calls, last_call_id(base_calls), today)
    events, wrong = appended(EVENTS, EVENTS_HEADER, at(merge_base, EVENTS), at(args.head, EVENTS))
    problems += wrong + event_problems(events, today)
    if problems:
        print("GATE FAILED: calls")
        for p in problems:
            print(f"  - {p}")
        return 1
    print(f"calls check passed ({len(calls)} new calls, {len(events)} new events)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
