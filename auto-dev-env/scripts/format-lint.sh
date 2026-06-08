#!/usr/bin/env bash
# PostToolUse: 편집파일 포맷/린트(있을 때만). 절대 차단하지 않음.
set -uo pipefail
f="${1:-}"
if [ -z "$f" ] && [ ! -t 0 ]; then f="$(cat 2>/dev/null | jq -r '.tool_input.file_path // .tool_input.path // empty' 2>/dev/null)"; fi
{ [ -z "$f" ] || [ ! -f "$f" ]; } && exit 0
case "$f" in *.ts|*.tsx|*.js|*.jsx|*.json|*.css|*.md) npx --no-install prettier --write "$f" >/dev/null 2>&1 || true ;; esac
case "$f" in *.ts|*.tsx|*.js|*.jsx) npx --no-install eslint --fix "$f" >/dev/null 2>&1 || true ;; esac
exit 0
