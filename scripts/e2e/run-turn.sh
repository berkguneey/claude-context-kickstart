#!/bin/bash
# Run one turn of a headless kickoff against an EMPTY folder, with this checkout's plugin.
#
#   KICKSTART_E2E_DIR=/path/to/empty/folder scripts/e2e/run-turn.sh 1 "your first prompt"
#   KICKSTART_E2E_DIR=/path/to/empty/folder scripts/e2e/run-turn.sh 2 "A"
#
# Turn 1 starts a session; later turns resume it. Each turn is logged as stream-json.
# This calls a real model and costs money; MAX_BUDGET (USD, default 10) caps each turn.
set -euo pipefail
N="${1:?turn number}"; PROMPT="${2:?prompt}"
DIR="${KICKSTART_E2E_DIR:?set KICKSTART_E2E_DIR to an empty folder}"
LOGS="${KICKSTART_E2E_LOGS:-${TMPDIR:-/tmp}/kickstart-e2e}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PLUGIN="${KICKSTART_E2E_PLUGIN:-$(cd "$SCRIPT_DIR/../.." && pwd)/plugins/kickstart}"
MAX_BUDGET="${MAX_BUDGET:-10}"
mkdir -p "$LOGS"; cd "$DIR"
# Without this a tester's own hooks and plugins steer the run; e.g. KICKSTART_E2E_ARGS="--setting-sources project,local"
read -ra EXTRA <<< "${KICKSTART_E2E_ARGS:-}"
RES=()
[ "$N" != "1" ] && [ -f "$LOGS/sid.txt" ] && RES=(--resume "$(cat "$LOGS/sid.txt")")
[ "$N" = "1" ] && rm -f "$LOGS"/turn*.jsonl "$LOGS/sid.txt"
claude -p "$PROMPT" ${RES[@]+"${RES[@]}"} \
  --plugin-dir "$PLUGIN" ${EXTRA[@]+"${EXTRA[@]}"} \
  --permission-mode acceptEdits \
  --allowedTools "WebSearch,WebFetch,Read,Write,Edit,Glob,Grep,Skill,Bash(date *),Bash(ls *),Bash(wc *),Bash(git ls-files *),Bash(git log *),Bash(git status *),Bash(git rev-parse *)" \
  --output-format stream-json --verbose --max-turns 80 --max-budget-usd "$MAX_BUDGET" \
  > "$LOGS/turn$N.jsonl" 2> "$LOGS/turn$N.err"
python3 - "$LOGS" "$N" <<'PY'
import json, sys
logs, n = sys.argv[1], sys.argv[2]
for line in open(f"{logs}/turn{n}.jsonl"):
    try:
        e = json.loads(line)
    except ValueError:
        continue
    if e.get("type") == "system" and e.get("subtype") == "init":
        open(f"{logs}/sid.txt", "w").write(e["session_id"])
        break
PY
python3 "$SCRIPT_DIR/parse.py" "$LOGS/turn$N.jsonl"
