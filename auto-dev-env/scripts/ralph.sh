#!/usr/bin/env bash
# 거짓완료 방지: '완료' 주장해도 N회 재투입해 재확인.
set -uo pipefail
TASK="${1:?작업 설명 필요}"; MAX="${2:-5}"
for i in $(seq 1 "$MAX"); do
  echo "=== Ralph $i/$MAX ==="
  out="$(claude -p "$TASK 진행. 모든 테스트 통과+요구 충족 시에만 마지막 줄에 정확히 DONE 출력." \
        --permission-mode acceptEdits --allowedTools Edit "Bash(npm test)" --max-turns 20 2>&1)" || true
  echo "$out" | tail -5
  echo "$out" | tail -3 | grep -q '\bDONE\b' && { echo "완료확인($i)"; exit 0; }
done
echo "MAX 도달 — 사람 점검"; exit 1
