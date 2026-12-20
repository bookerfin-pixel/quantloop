"""PROTECTED. The agent's shell: which Claude Code it runs on, which commands that shell takes, and what is known
of a run afterwards.

From the run of 2026-12-15 to that of 2026-12-20 every note said shell commands had been refused, and no test, gate
check or bench reading was run. The workflow installed whatever Claude Code was newest each day; the run of the
15th was the first on 2.1.347, whose changelog marks a breaking change to which shell commands need an allow rule
(and the first after the brain's calls gave the agent new files to write). The run's log cannot be read without
signing in, so which command was refused was never known. Three things follow, and these tests hold them:
the version is pinned in one place; every command the run sheet and CLAUDE.md tell the agent to run is on its
shell's list; and each pull request ends with a line the workflow writes about the run."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[2]
AGENT = REPO / ".github" / "workflows" / "agent.yml"
SHEET = REPO / ".github" / "agent_prompt.md"
MANUAL = REPO / "CLAUDE.md"
RUN_LINE = REPO / ".github" / "run_line.sh"


def workflow() -> dict:
    return yaml.safe_load(AGENT.read_text(encoding="utf-8"))


def step(name: str) -> dict:
    return [s for s in workflow()["jobs"]["propose"]["steps"] if s.get("name") == name][0]


def rules() -> list[str]:
    """The shell commands on the list, as written between the brackets of each Bash(...)."""
    listed = re.search(r'--allowedTools "([^"]+)"', step("Run the agent")["run"]).group(1).split(",")
    assert all(t for t in listed)
    return [t[len("Bash("):-1] for t in listed if t.startswith("Bash(") and t.endswith(")")]


def allowed(command: str) -> bool:
    """One plain command against the list, as Claude Code's own pages put it: everything before the first * is
    matched as written, and a rule that ends in a space and a * also takes the bare command."""
    for rule in rules():
        if "*" not in rule:
            if command == rule:
                return True
            continue
        head = rule.split("*", 1)[0]
        if command.startswith(head) or (rule.endswith(" *") and command == head.rstrip()):
            return True
    return False


FIRST_WORDS = ("python", "python3", "pytest", "git", "gh", "wc", "cat", "ls", "head", "tail", "date", "grep", "sed")


def told_to_run() -> list[str]:
    """Every command the run sheet and CLAUDE.md name: the lines of "Commands you will use", and whatever stands
    between backticks and begins with a command's name."""
    manual = MANUAL.read_text(encoding="utf-8")
    block = manual.split("## Commands you will use", 1)[1]
    found = [l.strip() for l in block.splitlines() if l.startswith("    ") and l.strip()]
    for text in (manual, SHEET.read_text(encoding="utf-8")):
        for quoted in re.findall(r"`([^`\n]+)`", text):
            if quoted.split(" ")[0] in FIRST_WORDS:
                found.append(quoted.strip())
    return sorted(set(found))


def test_the_version_of_claude_code_is_pinned_and_in_one_place():
    wf = workflow()
    assert re.fullmatch(r"\d+\.\d+\.\d+", wf["env"]["CLAUDE_CODE_VERSION"]), "an exact version, not a tag or a range"
    assert step("Install Claude Code")["run"].strip() == 'npm install -g "@anthropic-ai/claude-code@${CLAUDE_CODE_VERSION}"'
    assert AGENT.read_text(encoding="utf-8").count("@anthropic-ai/claude-code") == 1


def test_every_command_the_agent_is_told_to_run_is_on_its_shells_list():
    commands = told_to_run()
    assert len(commands) > 20, "the sheet and the manual name more commands than this found"
    for named in ("python -m bot.wide", "python gate/check_calls.py --base origin/main --head HEAD",
                  "gh pr view <n> --comments", "wc -m FINDINGS.md", 'git add -A && git commit -m "<message>"'):
        assert named in commands, named
    refused = [(c, part) for c in commands for part in (p.strip() for p in c.split("&&")) if not allowed(part)]
    assert not refused, f"told to run, and not on the shell's list: {refused}"


def test_the_list_takes_plain_reading_commands_by_name():
    # these needed no rule until Claude Code 2.1.347; named here, they are taken whatever the version makes of them
    for command in ('echo "exit $?"', 'grep -n "^C[0-9]" brain/calls.csv', "cd /home/runner/work/quantloop/quantloop",
                    "pwd", "sed -n 1,20p LEDGER.md", "git rev-parse HEAD", "diff a b", "sort x", "du -sh state"):
        assert allowed(command), command


def test_the_guard_rails_stay_where_they_were():
    script = step("Run the agent")["run"]
    assert "--permission-mode dontAsk" in script
    listed = rules()
    assert "*" not in listed and "" not in listed
    for never in ("git push", "git reset", "git rebase", "git checkout -b", "gh pr merge", "gh pr close", "gh pr create",
                  "gh workflow run bot.yml", "gh api repos", "gh secret list", "curl https://example.com",
                  "wget https://example.com", "rm -rf state", "sudo ls", "bash -c ls", "sh -c ls", "pip install x",
                  "npm install x", "sed -i s/a/b/ LEDGER.md", "find . -delete", "xargs rm", "env", "printenv"):
        assert not allowed(never), never


def test_a_refusal_is_for_one_command_and_the_sheet_says_so():
    for text in (SHEET.read_text(encoding="utf-8"), MANUAL.read_text(encoding="utf-8")):
        assert "refused alone" in text and "SHELL REFUSED, for Fin:" in text
        assert "bench reading because" in text


def run_line(result, tmp_path: Path) -> str:
    if shutil.which("jq") is None:
        pytest.skip("jq is not installed here; GitHub's runners have it")
    path = tmp_path / "agent_output.json"
    if result is not None:
        path.write_text(result if isinstance(result, str) else json.dumps(result), encoding="utf-8")
    out = subprocess.run(["bash", str(RUN_LINE), "2.1.346", str(path)], capture_output=True, text=True)
    assert out.returncode == 0 and out.stdout.count("\n") == 1, (out.stdout, out.stderr)
    return out.stdout.strip()


def test_the_run_line_says_what_ran_and_what_was_refused(tmp_path):
    line = run_line({"type": "result", "num_turns": 14, "duration_ms": 95321, "result": "done", "permission_denials": [
        {"tool_name": "Bash", "tool_input": {"command": 'echo "exit=$?"'}},
        {"tool_name": "Bash", "tool_input": {"command": 'grep -n "^C[0-9]" brain/calls.csv'}},
        {"tool_name": "Bash", "tool_input": {"command": "  cd /repo && python x.py"}},
        {"tool_name": "WebFetch", "tool_input": {"url": "https://example.com"}}]}, tmp_path)
    assert line == "Run: Claude Code 2.1.346, 14 turns, 95 s, 4 tool calls refused (Bash: cd, echo, grep; WebFetch)."
    assert run_line({"type": "result", "num_turns": 9, "duration_ms": 40100, "result": "ok", "permission_denials": []},
                    tmp_path) == "Run: Claude Code 2.1.346, 9 turns, 40 s, 0 tool calls refused."
    # a result with no list of refusals is not a run with none
    assert run_line({"type": "result", "num_turns": 9, "duration_ms": 40100, "result": "ok"}, tmp_path) == \
        "Run: Claude Code 2.1.346, 9 turns, 40 s, tool calls refused: not reported."


def test_nothing_the_agent_wrote_rides_out_on_the_run_line(tmp_path):
    secret = "sk-ant-oat01-AbCdEf0123456789"
    line = run_line({"type": "result", "num_turns": 3, "duration_ms": 1000, "result": f"the token is {secret}",
                     "permission_denials": [
                         {"tool_name": "Bash", "tool_input": {"command": f"{secret} --flag"}},
                         {"tool_name": "Bash", "tool_input": {"command": f"python -c 'print(1)' {secret}"}},
                         {"tool_name": "Bash", "tool_input": {"command": "abcdefghijklmnop q"}},
                         {"tool_name": secret, "tool_input": {}},
                         {"tool_name": "Bash", "tool_input": {"command": ["not", "a", "string"]}},
                         {"tool_name": "Bash"}, "not an object"]}, tmp_path)
    assert line == "Run: Claude Code 2.1.346, 3 turns, 1 s, 6 tool calls refused (Bash: other, python; other)."
    assert secret not in line and "token" not in line


def test_the_run_line_survives_a_result_it_cannot_read(tmp_path):
    for broken in ("not json", "", "[1, 2]", None):
        assert run_line(broken, tmp_path) == "Run: Claude Code 2.1.346; the run left no result to read."
        (tmp_path / "agent_output.json").unlink(missing_ok=True)
    odd = run_line({"num_turns": "many", "duration_ms": None, "permission_denials": "none"}, tmp_path)
    assert odd == "Run: Claude Code 2.1.346, n/a turns, n/a s, tool calls refused: not reported."


def test_the_workflow_reads_the_script_from_main_and_ends_the_pull_request_with_the_line():
    ran = step("Run the agent")["run"]
    assert 'git show "origin/main:.github/run_line.sh" > "$RUNNER_TEMP/run_line.sh"' in ran
    assert 'bash "$RUNNER_TEMP/run_line.sh" "${version:-unknown}" agent_output.json > .agent_line' in ran
    assert ran.index("> agent_output.json") < ran.index(".agent_line") < ran.index("rm -f agent_output.json")
    opened = step("Push and open pull request")["run"]
    assert opened.index("rm -f .agent_line") < opened.index("git status --porcelain"), "the line's file is never committed"
    assert 'if [ -n "$line" ]; then body="$body"$\'\\n\\n\'"$line"; fi' in opened
    assert opened.index('body="$body"') < opened.index("gh pr create")
