"""Gate 6: an experiment's prediction is on file before its result, and no family of ideas is searched for ever.

hypotheses/experiments.csv is the loop's trial and error. A plan line says what is asked, which number will settle
it and the chance the agent gives it. A result line says what came out and what that changes. A lesson is only
worth something if the guess was written first, so a result may only answer a plan that was already on main: the
plan merges in one run and the result comes in a later one. That proves the guess was filed first; it cannot prove
that nobody looked before guessing. Lines are only ever added.

Every look at the same history is another chance to be fooled by it, which is how the first bot fitted itself to
a market that never came. So each family gets LOOKS plans (Fin's own rule in his ASX system: a five look
budget). When they are spent the family waits for Fin, who can give it more in EXTRA. Run from the PR checkout:

    python <base>/gate/check_experiments.py --base origin/main --head HEAD
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import subprocess
import sys
from collections import Counter
from datetime import date, datetime, timedelta, timezone

PATH = "hypotheses/experiments.csv"
HEADER = ["id", "kind", "day", "family", "call", "words", "changes"]
FAMILIES = ("trend", "reversion", "breakout", "cross_coin", "calendar", "funding", "flows", "volatility", "sizing",
            "costs", "regime", "other")
OUTCOMES = ("held", "failed", "unclear")
LOOKS = 5               # plans a family may have in its life
EXTRA: dict[str, int] = {}      # more looks Fin has given a family, as {"trend": 5}
OPEN = 3                # plans that may wait for a result at once
WORDS = (40, 600)       # characters


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def at(rev: str) -> str | None:
    try:
        return git("show", f"{rev}:{PATH}")
    except subprocess.CalledProcessError:
        return None


def rows_of(text: str | None) -> list[dict]:
    return list(csv.DictReader(io.StringIO(text or "")))


def problems(base: str | None, head: str | None, today: date) -> tuple[list[str], int, int]:
    """What is wrong with the change, and how many plans and results it adds."""
    if head is None:
        return [f"{PATH} was removed"], 0, 0
    lines = head.splitlines()
    if not lines or lines[0] != ",".join(HEADER):
        return [f"{PATH}: its first line must be exactly {','.join(HEADER)}"], 0, 0
    old = (base or ",".join(HEADER)).rstrip("\n").splitlines()
    if lines[:len(old)] != old:
        return [f"{PATH}: a line already there was changed or removed; lines may only be added at the end"], 0, 0
    before = rows_of(base)
    plans = {r["id"]: r for r in before if r["kind"] == "plan"}
    done = {r["id"] for r in before if r["kind"] == "result"}
    looks = Counter(r["family"] for r in plans.values())
    last = max([int(i[1:]) for i in plans if re.fullmatch(r"E\d+", i or "")], default=0)
    out, n_plans, n_results = [], 0, 0
    for ln in (x for x in lines[len(old):] if x.strip()):
        got = next(csv.reader(io.StringIO(ln)), [])
        if len(got) != len(HEADER):
            out.append(f"{len(got)} fields where {len(HEADER)} belong (quote any text that has a comma in it): {ln[:80]}")
            continue
        r = dict(zip(HEADER, got))
        name = f"{r['id'] or '(no id)'} {r['kind']}"
        try:
            day = date.fromisoformat(r["day"]) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["day"]) else None
        except ValueError:
            day = None
        if day is None or not today - timedelta(days=1) <= day <= today:
            out.append(f"{name}: day must be today or yesterday (UTC), as YYYY-MM-DD, not {r['day']!r}")
        if not WORDS[0] <= len(r["words"].strip()) <= WORDS[1]:
            out.append(f"{name}: words is {WORDS[0]} to {WORDS[1]} characters")
        elif not re.search(r"\d", r["words"]):
            out.append(f"{name}: words must hold a number: the one that will settle it, or the one that came out")
        if r["kind"] == "plan":
            n_plans += 1
            last += 1
            if r["id"] != f"E{last}":
                out.append(f"{name}: the next id is E{last}")
            if r["family"] not in FAMILIES:
                out.append(f"{name}: family must be one of {', '.join(FAMILIES)}, not {r['family']!r}")
            looks[r["family"]] += 1
            allowed = LOOKS + EXTRA.get(r["family"], 0)
            if looks[r["family"]] > allowed:
                out.append(f"{name}: {r['family']} has had its {allowed} looks. Take the line out, and say in the note "
                           f"what they taught and whether the family deserves more; Fin can reopen it")
            if not re.fullmatch(r"0?\.\d{1,2}", r["call"]) or not 0.01 <= float(r["call"]) <= 0.99:
                out.append(f"{name}: call is the chance it holds, 0.01 to 0.99, not {r['call']!r}")
            if r["changes"].strip():
                out.append(f"{name}: changes is for the result; leave it empty in a plan")
        elif r["kind"] == "result":
            n_results += 1
            if r["id"] not in plans:
                out.append(f"{name}: no plan of that id was on main before this pull request. The guess comes first: "
                           f"merge the plan, and give the result on a later run")
            elif r["id"] in done:
                out.append(f"{name}: it already has its result")
            elif r["family"] != plans[r["id"]]["family"]:
                out.append(f"{name}: its plan's family is {plans[r['id']]['family']}")
            done.add(r["id"])
            if r["call"] not in OUTCOMES:
                out.append(f"{name}: call is {', '.join(OUTCOMES)}, not {r['call']!r}")
            if not WORDS[0] <= len(r["changes"].strip()) <= WORDS[1]:
                out.append(f"{name}: changes says what this changes about what is tried next, {WORDS[0]} to {WORDS[1]} characters")
        else:
            out.append(f"{name}: kind is plan or result")
    if n_plans > 1:
        out.append(f"{n_plans} plans in one pull request; one at a time, so that each can learn from the last")
    if n_plans and len(plans) + n_plans - len(done & set(plans)) > OPEN:
        out.append(f"more than {OPEN} plans would be waiting for a result; run one of those first")
    return out, n_plans, n_results


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--head", default="HEAD")
    ap.add_argument("--today", help="the UTC day to judge by (default: today)")
    args = ap.parse_args(argv)
    today = date.fromisoformat(args.today) if args.today else datetime.now(timezone.utc).date()
    merge_base = git("merge-base", args.base, args.head).strip()
    if PATH not in git("diff", "--name-only", merge_base, args.head).splitlines():
        print("no experiment planned or finished; experiments check not required")
        return 0
    wrong, plans, results = problems(at(merge_base), at(args.head), today)
    if wrong:
        print("GATE FAILED: experiments")
        for p in wrong:
            print(f"  - {p}")
        return 1
    print(f"experiments check passed ({plans} planned, {results} finished)")
    used = Counter(r["family"] for r in rows_of(at(args.head)) if r["kind"] == "plan")
    print("looks left: " + ", ".join(f"{f} {LOOKS + EXTRA.get(f, 0) - used[f]}" for f in FAMILIES))
    return 0


if __name__ == "__main__":
    sys.exit(main())
