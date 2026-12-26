"""PROTECTED. The loop learns from its failures and is not fooled by its successes: a prediction is on main before
its result, a family of ideas is not searched for ever, a proposal says which failures it learned from and which
kind of market it lives in (Fin, 2026-12-26)."""
from datetime import date
from pathlib import Path

import numpy as np
import pytest

from bot import regimes
from gate import check_experiments as ex
from gate import check_protected

REPO = Path(__file__).resolve().parents[2]
TODAY = date(2027, 1, 5)
HEAD = ",".join(ex.HEADER) + "\n"
ASK = "Do entries taken after a fall of 5% in a day beat random hours by 40 bps before costs"
GOT = "They made 12 bps less than random hours over 212 entries and lost in 4 of 6 years"
THEN = "Stop trying entries on one day falls; the next plan looks at exits instead"


def plan(n, family="trend", day="2027-01-05", call="0.40", words=ASK, changes=""):
    return f"E{n},plan,{day},{family},{call},{words},{changes}\n"


def result(n, family="trend", day="2027-01-05", call="failed", words=GOT, changes=THEN):
    return f"E{n},result,{day},{family},{call},{words},{changes}\n"


def said(base, head):
    return " | ".join(ex.problems(base, head, TODAY)[0])


def test_the_guess_is_on_main_before_the_answer():
    old = HEAD + plan(1, day="2027-01-04")
    assert ex.problems(HEAD, HEAD + plan(1), TODAY) == ([], 1, 0)
    assert ex.problems(old, old + result(1) + plan(2, "costs"), TODAY) == ([], 1, 1)
    assert "The guess comes first" in said(HEAD, HEAD + plan(1) + result(1))
    assert "already has its result" in said(old + result(1), old + result(1) + result(1))
    assert "changed or removed" in said(old, old.replace("0.40", "0.10") + result(1))
    assert "changed or removed" in said(old, HEAD)
    assert "was removed" in said(old, None)


def test_a_family_has_five_looks_and_then_it_is_closed():
    spent = HEAD + "".join(plan(i, day="2026-12-01") + result(i, day="2026-12-02") for i in range(1, ex.LOOKS + 1))
    assert ex.LOOKS == 5
    assert "has had its 5 looks" in said(spent, spent + plan(6))
    ex.EXTRA["trend"] = 1                                    # Fin reopens it
    try:
        assert said(spent, spent + plan(6)) == ""
    finally:
        del ex.EXTRA["trend"]
    assert said(spent, spent + plan(6, "volatility")) == ""
    waiting = HEAD + "".join(plan(i, day="2026-12-01") for i in range(1, ex.OPEN + 1))
    assert "waiting for a result" in said(waiting, waiting + plan(4))
    assert said(waiting, waiting + result(1) + plan(4)) == ""


@pytest.mark.parametrize("line, words", [
    (plan(2), "the next id is E1"), (plan(1, "vibes"), "family must be one of"), (plan(1, call="1"), "0.01 to 0.99"),
    (plan(1, call="0.00"), "0.01 to 0.99"),
    (plan(1, day="2026-12-01"), "today or yesterday"), (plan(1, words="see if it works"), "characters"),
    (plan(1, words="Does the slow trend rule do better than holding the coin over the years"), "must hold a number"),
    (plan(1, changes="x"), "leave it empty"), (plan(1) + plan(2), "one at a time"), ("E1,plan\n", "fields where 7 belong"),
])
def test_a_plan_out_of_its_form_is_refused(line, words):
    assert words in said(HEAD, HEAD + line)


def test_a_damaged_line_is_refused_and_never_crashes_the_gate():
    old = HEAD + plan(1, day="2027-01-04")
    for junk in ("x\n", ",,,,,,\n", '"open quote,plan\n', "E,plan,,,,,\n", "Eé,result,2027-13-45,trend,held,1,2\n", ",".join("1" * 40) + "\n",
                 plan(2).replace("0.40", "NaN"), plan(2).replace("0.40", "1e-1"), result(1).replace("E1", "E01"), "\x00\n"):
        wrong, _, _ = ex.problems(old, old + junk, TODAY)
        assert wrong, junk
    assert ex.problems("not the header\n", old, TODAY)[0] and ex.problems(None, old.replace("2027-01-04", "2027-01-05"), TODAY)[0] == []
    crlf = old + plan(2, "costs").replace("\n", "\r\n")
    assert said(old, crlf) == ""
    quoted = plan(2, "costs", words=f'"{ASK}, on both halves"')
    assert said(old, old + quoted) == ""


def test_the_rules_leave_room_to_think():
    """They were pressure tested on the day they were written: no quota, no forced story, a way in for a new idea,
    and a specialist is kept on paper and not thrown away."""
    manual = " ".join((REPO / "CLAUDE.md").read_text(encoding="utf-8").split())
    for words in ("There is no quota.", '"Cannot tell" is a proper answer', "`So next: nothing yet`", "a truly new idea is welcome",
                  "it is a specialist", "Do not shape an idea until it passes", "It cannot see whether you peeked", "Say which to drop."):
        assert words in manual, words


def test_a_result_says_what_it_changes():
    old = HEAD + plan(1, day="2027-01-04")
    assert "what this changes" in said(old, old + result(1, changes=""))
    assert "call is held, failed, unclear" in said(old, old + result(1, call="good"))
    assert "its plan's family is trend" in said(old, old + result(1, "costs"))


def test_the_gate_runs_it_and_the_agent_may_write_only_the_record():
    job = (REPO / ".github" / "workflows" / "gate.yml").read_text(encoding="utf-8")
    assert "python ../base/gate/check_experiments.py --base origin/main --head HEAD" in job
    patterns = check_protected.load_patterns(REPO / "PROTECTED.txt")
    for path, kept in ((ex.PATH, False), ("gate/check_experiments.py", True), ("bot/regimes.py", True)):
        assert any(check_protected.matches(path, p) for p in patterns) is kept, path
    assert (REPO / ex.PATH).read_text(encoding="utf-8").splitlines()[0] == ",".join(ex.HEADER)
    for name in ("CLAUDE.md", ".github/agent_prompt.md"):
        text = " ".join((REPO / name).read_text(encoding="utf-8").split())
        assert ex.PATH in text and "`NO EXPERIMENT:`" in text and "`So next:`" in text and "ONE MARKET ONLY" in text


def test_windows_are_sorted_by_the_market_and_read_against_the_books_own_exposure():
    down, still, up = np.full(240, -0.003), np.zeros(240), np.full(240, 0.003)
    basket = np.concatenate([down, still, up])
    rows = regimes.windows(0.5 * basket, basket, 0.5)
    kinds = regimes.by_kind(rows)
    assert len(rows) == 720 - 60 + 1 and all(kinds[k]["judged"] for k in regimes.KINDS)
    assert all(abs(kinds[k]["skill"]) < 0.01 for k in regimes.KINDS)        # half the market held is no skill in any of them
    assert regimes.separate([0, 1, 59, 60, 61, 120]) == 3
    assert [regimes.kind_of(x) for x in (-0.10, -0.09, 0.09, 0.10)] == ["falling", "flat", "flat", "rising"]
    one = regimes.by_kind(regimes.windows(np.where(basket > 0, 0.006, -0.002), basket, 0.5))
    assert "ONE MARKET ONLY: ahead only when the market is rising" in regimes.line(one)
    few = regimes.by_kind(regimes.windows(up[:100], up[:100], 0.5))
    assert "rising not judged (1 separate)" in regimes.line(few) and "too few kinds" in regimes.line(few)


def test_a_proposal_names_what_it_learned_from_and_carries_its_regimes_line(tmp_path):
    from tests.gate.test_bench import ENTRY, ledger_check
    learned, taken = "- Learned from: H1, which paid too much in costs; this one trades less.", "- Regimes: not taken: no time"
    assert learned in ENTRY and taken in ENTRY
    vague = ledger_check(tmp_path / "a", ENTRY.replace(learned, "- Learned from: the earlier tests, in general."))
    assert vague.returncode == 1 and "must name the results it builds on" in vague.stdout
    new = ledger_check(tmp_path / "e", ENTRY.replace(learned, "- Learned from: new: it rests on published work on funding, and nothing on file is near it."))
    assert new.returncode == 0, new.stdout + new.stderr
    none = ledger_check(tmp_path / "b", ENTRY.replace(taken + "\n", ""))
    assert none.returncode == 1 and "missing a filled '- Regimes:' line" in none.stdout
    loose = ledger_check(tmp_path / "c", ENTRY.replace(taken, "- Regimes: works everywhere"))
    assert loose.returncode == 1 and "must carry the line `python -m bot.regimes` printed" in loose.stdout
    v = {"windows": 90, "separate": 4, "judged": True, "net": 0.0, "skill": 0.01, "ahead": 0.6}
    real = ledger_check(tmp_path / "d", ENTRY.replace(taken, "- Regimes: " + regimes.line({k: v for k in regimes.KINDS})))
    assert real.returncode == 0, real.stdout + real.stderr


def test_nothing_else_in_bot_reads_the_regimes_and_they_write_nothing():
    for path in sorted((REPO / "bot").glob("*.py")):
        text = path.read_text(encoding="utf-8")
        if path.name != "regimes.py":
            assert "regimes" not in text, path.name
        else:
            assert "write_text" not in text and "open(" not in text and "to_csv" not in text
