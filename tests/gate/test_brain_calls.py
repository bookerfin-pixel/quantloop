"""PROTECTED. The brain's calls and events: that the gate lets a pull request only add lines at the end of
brain/calls.csv and brain/events.csv, each in the form the scorer reads, and that the scorer grades a call on its
day by the bot's own closes or the markers row, against a coin and against "nothing changes", and measures BTC
around each kind of event against its usual move."""
import csv
import subprocess
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest

from bot import brain, config
from gate import check_calls

REPO = Path(__file__).resolve().parents[2]
CALLS_HEAD = "id,made,subject,test,level,by,p,why\n"
EVENTS_HEAD = "day,kind,note,source\n"
TODAY = "2026-12-03"


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True,
                          env={"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                               "GIT_COMMITTER_EMAIL": "t@t", "PATH": "/usr/bin:/bin:/usr/local/bin"}).stdout


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A repo whose main holds the two files with a call and an event, and a branch to change them on."""
    git(tmp_path, "init", "-q", "-b", "main")
    (tmp_path / "brain").mkdir()
    (tmp_path / "brain" / "calls.csv").write_text(CALLS_HEAD + "C1,2026-12-01,BTC,above,59490,2026-12-06,0.55,the June low holds\n")
    (tmp_path / "brain" / "events.csv").write_text(EVENTS_HEAD + "2026-12-01,etf_flows,a record month of outflows,coindesk\n")
    (tmp_path / "notes.md").write_text("x\n")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "main")
    git(tmp_path, "checkout", "-q", "-b", "pr")
    monkeypatch.chdir(tmp_path)
    return tmp_path


def propose(repo: Path, calls: str | None = None, events: str | None = None, notes: str | None = None) -> int:
    if calls is not None:
        (repo / "brain" / "calls.csv").write_text(calls)
    if events is not None:
        (repo / "brain" / "events.csv").write_text(events)
    if notes is not None:
        (repo / "notes.md").write_text(notes)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--allow-empty", "-m", "pr")
    return check_calls.main(["--base", "main", "--head", "HEAD", "--today", TODAY])


BASE_CALLS = CALLS_HEAD + "C1,2026-12-01,BTC,above,59490,2026-12-06,0.55,the June low holds\n"
BASE_EVENTS = EVENTS_HEAD + "2026-12-01,etf_flows,a record month of outflows,coindesk\n"


def test_lines_added_in_the_form_pass_and_a_pull_request_that_leaves_them_alone_is_not_asked(repo, capsys):
    assert propose(repo, notes="y\n") == 0 and "calls check not required" in capsys.readouterr().out
    calls = BASE_CALLS + ("C2,2026-12-03,ETH,below,1700,2026-12-10,0.6,ETH weaker than BTC\n"
                          'C3,2026-12-02,m4,turn,,2026-12-31,.15,"stablecoins shrink for weeks yet, as in 2022"\n')
    events = BASE_EVENTS + "2026-11-30,fed,Waller floats half a point,cointelegraph\n"
    assert propose(repo, calls, events) == 0
    assert "calls check passed (2 new calls, 1 new events)" in capsys.readouterr().out


@pytest.mark.parametrize("calls, said", [
    (CALLS_HEAD + "C1,2026-12-01,BTC,above,59000,2026-12-06,0.55,the June low holds\n", "a line already there was changed"),
    (CALLS_HEAD, "a line already there was changed"),
    ("id,made,subject,level,by,p,why\n", "its first line must be exactly"),
    (BASE_CALLS + "C3,2026-12-03,BTC,above,60000,2026-12-10,0.5,skips C2\n", "the next id is C2"),
    (BASE_CALLS + "C2,2026-11-20,BTC,above,60000,2026-12-10,0.5,made long ago\n", "made must be today or yesterday"),
    (BASE_CALLS + "C2,2026-12-03,BTC,above,60000,2026-12-03,0.5,decided the day it was made\n", "by must be a day after made"),
    (BASE_CALLS + "C2,2026-12-03,BTC,above,60000,2028-01-01,0.5,too far\n", "by must be a day after made"),
    (BASE_CALLS + "C2,2026-12-03,BTC,up,60000,2026-12-10,0.5,no such test\n", "tests above or below"),
    (BASE_CALLS + "C2,2026-12-03,BTC,above,,2026-12-10,0.5,no level\n", "needs a level"),
    (BASE_CALLS + "C2,2026-12-03,m4,turn,5,2026-12-10,0.5,a marker with a level\n", "has no level"),
    (BASE_CALLS + "C2,2026-12-03,m4,up,,2026-12-10,0.5,no such marker test\n", "tests lower, turn, neither"),
    (BASE_CALLS + "C2,2026-12-03,SOL,above,100,2026-12-10,0.5,not a subject\n", "subject must be one of"),
    (BASE_CALLS + "C2,2026-12-03,BTC,above,60000,2026-12-10,1,certain\n", "p is a chance from 0.01 to 0.99"),
    (BASE_CALLS + "C2,2026-12-03,BTC,above,60000,2026-12-10,0.555,too fine\n", "p is a chance from 0.01 to 0.99"),
    (BASE_CALLS + "C2,2026-12-03,BTC,above,60000,2026-12-10,0.5,\n", "why is one line of reason"),
    (BASE_CALLS + "C2,2026-12-03,BTC,above,60000,2026-12-10,0.5," + "x" * 301 + "\n", "why is one line of reason"),
    (BASE_CALLS + "C2,2026-12-03,BTC,above,60000,2026-12-10,0.5\n", "fields where 8 belong"),
    (BASE_CALLS + "".join(f"C{i},2026-12-03,BTC,above,6{i}000,2026-12-10,0.5,many\n" for i in range(2, 13)), "at most 10"),
])
def test_anything_but_lines_in_the_form_added_at_the_end_is_refused(repo, capsys, calls, said):
    assert propose(repo, calls) == 1
    out = capsys.readouterr().out
    assert out.startswith("GATE FAILED: calls") and said in out, out


@pytest.mark.parametrize("events, said", [
    (EVENTS_HEAD, "a line already there was changed"),
    (BASE_EVENTS + "2026-11-20,fed,too old,coindesk\n", "within the last 7 days"),
    (BASE_EVENTS + "2026-12-04,fed,tomorrow,coindesk\n", "within the last 7 days"),
    (BASE_EVENTS + "2026-12-02,rumour,not a kind,coindesk\n", "kind must be one of"),
    (BASE_EVENTS + "2026-12-02,fed,,coindesk\n", "note is one line"),
    (BASE_EVENTS + "2026-12-02,fed,a note,\n", "source names the feed"),
])
def test_an_event_out_of_its_form_is_refused(repo, capsys, events, said):
    assert propose(repo, events=events) == 1
    out = capsys.readouterr().out
    assert out.startswith("GATE FAILED: calls") and said in out, out


def test_removing_a_file_is_refused(repo, capsys):
    (repo / "brain" / "calls.csv").unlink()
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "gone")
    assert check_calls.main(["--base", "main", "--head", "HEAD", "--today", TODAY]) == 1
    assert "brain/calls.csv was removed" in capsys.readouterr().out


def test_the_gate_runs_it_and_the_files_on_main_are_in_the_form():
    job = (REPO / ".github" / "workflows" / "gate.yml").read_text(encoding="utf-8")
    assert "python ../base/gate/check_calls.py --base origin/main --head HEAD" in job and "- name: 5. Brain calls and events" in job
    for path, header in ((REPO / "brain" / "calls.csv", check_calls.CALLS_HEADER), (REPO / "brain" / "events.csv", check_calls.EVENTS_HEADER)):
        lines = path.read_text(encoding="utf-8").splitlines()
        assert lines[0] == ",".join(header)
        rows, problems = check_calls.appended(str(path), header, None, path.read_text(encoding="utf-8"))
        assert problems == []
    assert brain.CALLS_HEADER == check_calls.CALLS_HEADER and brain.EVENTS_HEADER == check_calls.EVENTS_HEADER
    from gate import check_protected
    patterns = check_protected.load_patterns(REPO / "PROTECTED.txt")
    assert not any(check_protected.matches("brain/calls.csv", p) for p in patterns)          # the agent writes them
    assert any(check_protected.matches("gate/check_calls.py", p) for p in patterns)


# --- the scorer -----------------------------------------------------------------------------

def days(first: str, n: int) -> list[str]:
    d0 = date.fromisoformat(first)
    return [(d0 + timedelta(days=i)).isoformat() for i in range(n)]


CLOSES = {"BTC": {d: 100.0 + i for i, d in enumerate(days("2026-08-01", 140))},
          "ETH": {d: 50.0 - 0.1 * i for i, d in enumerate(days("2026-08-01", 140))}}
MARKS = {"2026-11-19": {"m4": "lower", "m7": "n/a"}, "2026-11-28": {"m4": "lower", "m7": "n/a"}}


def call(**kw) -> dict:
    base = {"id": "C1", "made": "2026-11-20", "subject": "BTC", "test": "above", "level": "200", "by": "2026-11-29",
            "p": "0.6", "why": "w"}
    return {**base, **kw}


def test_a_call_is_graded_on_its_day_against_a_coin_and_against_nothing_changing():
    # BTC on 29 Nov is 100 + 120 = 220: above 200 came true; on 19 Nov (before the call) it was 210, already above
    g = brain.grade(call(), CLOSES, MARKS)
    assert g == {"outcome": 1, "brier": pytest.approx(0.16), "stay_p": 0.75, "stay_brier": pytest.approx(0.0625)}
    g = brain.grade(call(test="below", p="0.3"), CLOSES, MARKS)
    assert g["outcome"] == 0 and g["brier"] == pytest.approx(0.09) and g["stay_p"] == 0.25
    assert brain.grade(call(subject="ETH", test="below", level="40"), CLOSES, MARKS)["outcome"] == 1     # 38 on the day
    assert brain.grade(call(by="2027-01-30"), CLOSES, MARKS) is None                                    # its day has not come
    m = brain.grade(call(subject="m4", test="turn", level="", by="2026-11-28", p="0.2"), CLOSES, MARKS)
    assert m["outcome"] == 0 and m["brier"] == pytest.approx(0.04) and m["stay_p"] == 0.25
    assert brain.grade(call(subject="m7", test="lower", level="", by="2026-11-28"), CLOSES, MARKS) is None   # not measured


def test_an_event_is_set_against_the_usual_move_of_the_ninety_days_before():
    closes = {d: 100.0 for d in days("2026-08-01", 120)}
    for i, d in enumerate(days("2026-08-01", 120)):
        closes[d] = 100.0 * (1.01 if i % 2 else 1.0)          # a usual day moves 1% one way or the other
    closes["2026-10-15"] = closes["2026-10-14"] * 0.95         # the event's day: down 5%
    m = brain.event_moves("2026-10-15", closes)
    assert m["day"] == pytest.approx(-0.05) and m["size_day"] == pytest.approx(5.0, rel=0.02)
    assert m["week"] == pytest.approx(closes["2026-10-21"] / closes["2026-10-14"] - 1)
    assert brain.event_moves("2026-07-01", closes) is None     # no close the day before


@pytest.fixture
def root(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "ROOT", tmp_path)
    monkeypatch.setattr(config, "STATE", tmp_path / "state")
    monkeypatch.setattr(config, "CANDLES", tmp_path / "state" / "candles")
    (tmp_path / "brain").mkdir()
    return tmp_path


def test_the_score_is_written_with_its_calibration_and_the_event_table(root, monkeypatch):
    monkeypatch.setattr(brain, "daily_closes", lambda coin: CLOSES[coin])
    (root / "state" / "brain").mkdir(parents=True)
    with (root / "state" / "brain" / "markers.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["day", "m4", "m7"])
        for d, r in MARKS.items():
            w.writerow([d, r["m4"], r["m7"]])
    (root / "brain" / "calls.csv").write_text(
        CALLS_HEAD + "C1,2026-11-20,BTC,above,200,2026-11-29,0.6,a\n" + "C2,2026-11-20,BTC,above,300,2026-11-29,0.7,b\n"
        + "C3,2026-11-20,m7,lower,,2026-11-28,0.5,c\n" + "C4,2026-12-01,BTC,above,200,2027-01-30,0.5,d\n")
    (root / "brain" / "events.csv").write_text(EVENTS_HEAD + "2026-11-17,ai,one,coindesk\n2026-11-21,hack,two,theblock\n")
    now = int(datetime(2026, 12, 3, tzinfo=timezone.utc).timestamp())
    st = brain.score(now)
    assert st == {"calls": 4, "graded": 2, "waiting": 1, "void": 1, "events": 2,
                  "brier": pytest.approx((0.16 + 0.49) / 2), "stay_brier": pytest.approx(0.0625)}   # both said "not above 300" stays
    scores = list(csv.DictReader((root / "state" / "brain" / "scores.csv").open()))
    assert [r["id"] for r in scores] == ["C1", "C2"] and list(scores[0]) == brain.SCORE_COLUMNS
    text = (root / "state" / "brain" / "SCORE.md").read_text()
    assert "4 on file: 2 graded, 1 waiting for their day, 1 that could not be graded" in text
    assert "the calls 0.325; a coin (50% on everything) 0.250" in text and "too few to say much" in text
    assert "| 60% to 80% | 2 | 65% | 50% |" in text
    assert "| ai | 1 | +0.5% | +3.4% |" in text and "| hack | 1 |" in text          # 207 to 208, and to 214
    # the README carries one line of it
    (root / "state" / "brain" / "markers.csv").unlink()     # (this test's markers file has two columns, not all)
    readme = brain.readme(now, [])
    assert "Score: 2 graded calls, Brier 0.325 against a coin's 0.250" in readme


def test_a_run_scores_and_a_scorer_that_fails_stops_nothing_else(root, monkeypatch):
    calls = []
    monkeypatch.setattr(brain, "score", lambda now: calls.append(now) or {"graded": 0})
    monkeypatch.setattr(brain, "http_get", lambda url, params=None, **kw: (None, b"", "offline"))
    monkeypatch.setattr(brain, "write_markers", lambda now: {"written": [], "newest_close": brain._day(now)})
    st = brain.collect(1796256000)                         # every source offline: red for that, not for the score
    assert calls == [1796256000] and st["score"] == {"graded": 0}
    assert not any("scored" in f for f in st["failed"])

    def boom(now):
        raise ValueError("a call in a shape nobody expected")
    monkeypatch.setattr(brain, "score", boom)
    st = brain.collect(1796256000)
    assert any(f.startswith("FAILED: the calls could not be scored: ValueError") for f in st["failed"])
    assert "markers" in st and (root / "state" / "brain" / "README.md").exists()     # the rest of the run went on
