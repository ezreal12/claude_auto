#!/usr/bin/env bash
# Stop hook: typecheck/lint/test 실패 시 exit 2로 '완료'를 차단(거짓완료/false-green 방지).
# 루트뿐 아니라 backend/ frontend/ 등 하위 프로젝트(폴리레포 구조)도 검사한다. 도구/프로젝트가 없으면 graceful 통과.
set -uo pipefail
cd "${CLAUDE_PROJECT_DIR:-.}"
fail=0; note(){ echo "[end-of-turn-check] $*" >&2; }

# Node/TS 프로젝트 검사: package.json의 typecheck/lint/test 스크립트 + tsconfig 폴백.
check_node(){
  local d="$1"; [ -f "$d/package.json" ] || return 0
  ( cd "$d" || exit 0
    if jq -e '.scripts.typecheck' package.json >/dev/null 2>&1; then npm run -s typecheck || exit 3
    elif [ -f tsconfig.json ] && npx --no-install tsc --version >/dev/null 2>&1; then npx --no-install tsc --noEmit || exit 3; fi
    jq -e '.scripts.lint' package.json >/dev/null 2>&1 && { npm run -s lint || exit 3; }
    jq -e '.scripts.test' package.json >/dev/null 2>&1 && { npm test --silent || exit 3; }
  ) || { note "node 검증 실패: $d"; fail=1; }
}

# Python 프로젝트 검사: ruff(있으면) + pytest(테스트 있으면).
check_py(){
  local d="$1"
  { [ -f "$d/pyproject.toml" ] || [ -f "$d/requirements.txt" ] || [ -f "$d/pytest.ini" ]; } || return 0
  ( cd "$d" || exit 0
    if command -v ruff >/dev/null 2>&1 && [ -f pyproject.toml ]; then ruff check . || exit 3; fi
    if [ -d tests ] || ls test_*.py ./*_test.py >/dev/null 2>&1; then
      if command -v pytest >/dev/null 2>&1; then pytest -q || exit 3
      elif python -c 'import pytest' >/dev/null 2>&1; then python -m pytest -q || exit 3; fi
    fi
  ) || { note "python 검증 실패: $d"; fail=1; }
}

for d in . backend frontend server client api web services/* apps/*; do
  [ -d "$d" ] || continue
  check_node "$d"
  check_py "$d"
done

[ "$fail" -ne 0 ] && { note "검증 실패 — 완료하지 말고 수정"; exit 2; }
exit 0
