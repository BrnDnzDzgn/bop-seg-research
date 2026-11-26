#!/usr/bin/env bash
# Ralph loop: run the agent on PROMPT.md N times, one fresh context per iteration.
# Usage: ./ralph.sh [iterations]   (default 10)
#
# Uses Claude Code non-interactive mode (claude -p).
#   --permission-mode auto     a safety classifier approves/blocks each action instead of you
#   --permission-prompts none  nobody is watching, so anything that would ask you is denied
# If auto mode is not available on your plan, replace those two flags with:
#   --permission-mode acceptEdits --allowedTools "Bash"
# Run this on a machine/account where the agent can't damage anything important.
set -uo pipefail
cd "$(dirname "$0")"

N="${1:-10}"
mkdir -p logs

for i in $(seq 1 "$N"); do
  ts="$(date +%Y%m%d-%H%M%S)"
  echo "=== Ralph iteration $i/$N  ($ts) ==="
  if [ -f STOP ]; then echo "STOP file present — fix it, delete STOP, rerun."; cat STOP; break; fi
  claude -p "$(cat PROMPT.md)" --permission-mode auto --permission-prompts none \
    > "logs/iter_${ts}.log" 2>&1
  tail -n 5 "logs/iter_${ts}.log"

  # the agent creates a STOP file when it needs a human
  if [ -f STOP ]; then
    echo "Agent requested human input — stopping:"; cat STOP; break
  fi
done
