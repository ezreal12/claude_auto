#!/usr/bin/env bash
# PreToolUse(Bash): 위험 명령 차단(exit 2). stdin=JSON.
set -uo pipefail
cmd="$(cat | jq -r '.tool_input.command // empty' 2>/dev/null)"; [ -z "$cmd" ] && exit 0
for p in 'rm[[:space:]]+-[a-zA-Z]*r[a-zA-Z]*f[a-zA-Z]*[[:space:]]+/([[:space:]*]|$)' \
         'rm[[:space:]]+-[a-zA-Z]*f[a-zA-Z]*r[a-zA-Z]*[[:space:]]+/([[:space:]*]|$)' \
         'rm[[:space:]]+-[a-zA-Z]*[rf][a-zA-Z]*[[:space:]]+~([[:space:]/]|$)' \
         'rm[[:space:]].*--no-preserve-root' ':[[:space:]]*\(\)[[:space:]]*\{.*\};[[:space:]]*:' \
         'mkfs' 'dd[[:space:]]+if=' '>[[:space:]]*/dev/sd' \
         'git[[:space:]]+push.*--force.*\b(main|master)\b' 'curl[^|]*\|[[:space:]]*(sudo[[:space:]]+)?(ba)?sh' \
         'chmod[[:space:]]+-R[[:space:]]+777[[:space:]]+/'; do
  printf '%s' "$cmd" | grep -Eq "$p" && { echo "[security-check] 차단: $p" >&2; exit 2; }
done
exit 0
