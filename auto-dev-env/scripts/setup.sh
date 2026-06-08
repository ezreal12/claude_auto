#!/usr/bin/env bash
# 부트스트랩: Spec Kit 설치/초기화, gh 안내, 실행권한.
set -euo pipefail
cd "$(dirname "$0")/.."
echo "== Spec Kit =="; uv tool install specify-cli --from git+https://github.com/github/spec-kit.git || true
specify version 2>/dev/null || echo "specify 확인 실패(uv 경로 확인)"
[ -d .specify/templates ] || specify init . --integration claude --force || true
echo "== chmod =="; chmod +x scripts/*.sh
echo "== gh =="; command -v gh >/dev/null && gh --version | head -1 || echo "gh 미설치 — 백스테이지에 필요. https://cli.github.com 후 'gh auth login'"
cat <<'EOF'
== 다음 ==
export ANTHROPIC_API_KEY=...   # 헤드리스/CI
export TAVILY_API_KEY=...       # 선택(리서치 MCP)
프론트: claude → /market-spec "만들 것"
SDD:    scripts/sdd-headless.sh input/spec-draft.md
백:     PR 후 pr-review.yml + auto-merge.yml (branch protection 필요)
EOF
