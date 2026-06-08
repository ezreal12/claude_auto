#!/usr/bin/env bash
# 백스테이지: PR 헤드리스 리뷰 + 저위험+통과 시 승인·auto-merge.
# 사용: scripts/pr-review-merge.sh <PR번호/URL>  (전제: gh 인증, branch protection, Allow auto-merge)
set -euo pipefail
PR="${1:?PR 번호/URL 필요}"
command -v gh >/dev/null || { echo "gh 필요(scripts/setup.sh 참고)"; exit 1; }
gh pr diff "$PR" | claude -p --max-turns 3 \
  "이 PR diff를 보안·정확성·테스트 관점에서 리뷰. 마지막 줄에 'VERDICT: READY' 또는 'VERDICT: BLOCK'." \
  > /tmp/pr-review-out.txt || true
cat /tmp/pr-review-out.txt
adds="$(gh pr view "$PR" --json additions -q .additions 2>/dev/null || echo 9999)"
if grep -q 'VERDICT: READY' /tmp/pr-review-out.txt && [ "${adds:-9999}" -lt 50 ]; then
  echo "저위험+통과 → 승인 및 auto-merge"; gh pr review "$PR" --approve; gh pr merge "$PR" --auto --squash
else
  echo "조건 미충족 → 사람 리뷰 라우팅"
fi
