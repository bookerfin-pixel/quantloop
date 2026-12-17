"""PROTECTED. The agent's guard lets it work once for each tick of its schedule, however late GitHub starts the run.

Until 2026-12-17 the guard asked whether the agent had worked in the last 20 hours. GitHub starts a scheduled run
hours late, by a different amount each day, and on 2026-12-16 the run began 11 hours 39 minutes late, 17 hours 49
minutes after the one before it (itself 17 hours 50 minutes late). The guard took it for a duplicate and the agent
did not run that day. The guard now counts the runs since the schedule's last tick, and these tests run the very
lines of the workflow that work the tick out."""
import re
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
AGENT = REPO / ".github" / "workflows" / "agent.yml"


def utc(text: str) -> int:
    return int(datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp())


def workflow() -> dict:
    return yaml.safe_load(AGENT.read_text(encoding="utf-8"))


def guard_script() -> str:
    return workflow()["jobs"]["guard"]["steps"][0]["run"]


def cutoff_at(now: int) -> int:
    """The workflow's own two lines, with the clock set to `now`."""
    lines = guard_script().splitlines()
    clock = [l.strip() for l in lines if l.strip() == "now=$(date +%s)"]
    sums = [l.strip() for l in lines if l.strip().startswith("cutoff=$((")]
    assert len(clock) == 1 and len(sums) == 1, "the guard reads the clock once and works the tick out once"
    out = subprocess.run(["bash", "--noprofile", "--norc", "-ec", f"now={now}\n{sums[0]}\necho $cutoff"],
                         capture_output=True, text=True, check=True)
    return int(out.stdout.strip())


def counted(created: str, now: str) -> bool:
    """The guard's filter: a run counts when it was created after the cutoff."""
    return utc(created) > cutoff_at(utc(now))


def test_the_tick_is_the_hour_the_schedule_is_set_for():
    wf = workflow()
    on = wf.get("on", wf.get(True))                      # yaml reads a bare `on` as true
    minute, hour, *rest = on["schedule"][0]["cron"].split()
    assert rest == ["*", "*", "*"] and minute == "0"
    seconds = int(hour) * 3600
    summed = [l for l in guard_script().splitlines() if l.strip().startswith("cutoff=$((")][0]
    assert re.findall(r"\d+", summed) == [str(seconds), "86400", "86400", str(seconds)], \
        "the guard's tick and the cron line must name the same hour"


def test_the_cutoff_is_the_most_recent_tick_at_every_hour_of_three_days():
    start = datetime(2026, 12, 14, 0, 0, 0, tzinfo=timezone.utc)
    for h in range(72):
        for extra in (0, 1, 3599):
            now = start + timedelta(hours=h, seconds=extra)
            tick = now.replace(hour=22, minute=0, second=0)
            if tick > now:
                tick -= timedelta(days=1)
            assert cutoff_at(int(now.timestamp())) == int(tick.timestamp()), now


def test_the_run_of_16_december_is_not_taken_for_a_duplicate():
    # run 95 began 2026-12-15T15:50:28Z (the tick of 14 December, 17 hours 50 minutes late) and worked;
    # run 96 began 2026-12-16T09:39:03Z (the tick of 15 December, 11 hours 39 minutes late)
    assert cutoff_at(utc("2026-12-16T09:39:03Z")) == utc("2026-12-15T22:00:00Z")
    assert not counted("2026-12-15T15:50:28Z", now="2026-12-16T09:39:03Z")
    assert utc("2026-12-15T15:50:28Z") > utc("2026-12-16T09:39:03Z") - 72000, "the 20 hour rule did count it"


def test_a_second_run_for_the_same_tick_is_still_stopped():
    assert counted("2026-12-16T09:39:03Z", now="2026-12-16T12:00:00Z")      # an outside trigger later that morning
    assert counted("2026-12-15T22:05:00Z", now="2026-12-16T09:39:03Z")      # the outside trigger first, GitHub late
    assert not counted("2026-12-16T09:39:03Z", now="2026-12-16T22:00:05Z")  # the next tick's own run, on time


def test_the_guard_still_counts_only_runs_in_which_the_agent_ran_and_honours_force():
    script = guard_script()
    assert 'select(.name == "propose")' in script and "$GITHUB_RUN_ID" in script
    assert '[ "$FORCE" = "true" ] || [ "$worked" = "0" ]' in script
    assert "72000" not in script
