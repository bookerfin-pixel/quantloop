#!/usr/bin/env bash
# One line about an agent run, from the JSON that `claude -p --output-format json` wrote:
#   Run: Claude Code 2.1.346, 14 turns, 95 s, 2 tool calls refused (Bash: echo, grep).
# Usage: run_line.sh <version> <agent_output.json>
# The words in brackets are the tool's name and, for the shell, the first word of each refused command. A word
# is printed only when it is letters alone and at most 12 of them (anything else reads "other"), so nothing the
# agent wrote can ride out of the run on this line. A result with no list of refusals says "not reported", which
# is not the same as none. A file that is missing, empty or not JSON gives the version alone.
set -u
version="${1:-unknown}"
file="${2:-agent_output.json}"
if [ ! -s "$file" ] || ! jq -e 'type == "object"' "$file" > /dev/null 2>&1; then
  echo "Run: Claude Code ${version}; the run left no result to read."
  exit 0
fi
jq -r --arg v "$version" '
  def word: (tostring | split(" ") | map(select(length > 0)) | .[0] // "") as $w
            | if ($w | test("^[A-Za-z]{1,12}$")) then $w else "other" end;
  def num(f): (f | if type == "number" then . else null end);
  (.permission_denials | if type == "array" then map(select(type == "object")) else null end) as $d
  | "Run: Claude Code \($v), \(num(.num_turns) // "n/a") turns, "
    + (if num(.duration_ms) then "\(num(.duration_ms) / 1000 | floor) s" else "n/a s" end)
    + ", "
    + (if $d == null then "tool calls refused: not reported"
       else ($d | map(select(.tool_name == "Bash") | (.tool_input.command? // "") | word) | unique) as $cmds
          | ($d | map(select(.tool_name != "Bash") | (.tool_name? // "") | word) | unique) as $tools
          | "\($d | length) tool calls refused"
            + (if ($d | length) > 0
               then " (" + ([ (if ($cmds | length) > 0 then "Bash: " + ($cmds | join(", ")) else empty end),
                              (if ($tools | length) > 0 then ($tools | join(", ")) else empty end) ] | join("; ")) + ")"
               else "" end)
       end)
    + "."
' "$file" 2>/dev/null || echo "Run: Claude Code ${version}; the run's result could not be read."
