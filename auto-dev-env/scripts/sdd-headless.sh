#!/usr/bin/env bash
# 헤드리스 SDD 체이닝: input/spec-draft.md → speckit 단계 무인 실행(게이트1 직전까지).
# - 권한: --dangerously-skip-permissions (speckit가 mkdir/cp/git 등 Bash를 쓰므로 필요).
#         위험명령은 PreToolUse 보안훅(scripts/security-check.sh)이 skip 모드에서도 그대로 차단함(검증완료).
# - 로깅: 각 단계를 scripts/trace-run.sh로 추적 → test-evidence/traces/<step>.jsonl(원본) + .trace.txt(렌더).
#         모델의 thinking/text/tool_use(도구+입력)/tool_result가 전부 파일로 남는다.
# - git 확장 훅(.specify/extensions.yml)은 비활성화 전제: 필수 before_specify 훅이 중첩 Skill 호출을 일으켜
#   헤드리스에서 부모 명령이 spec.md 생성 단계로 못 이어지고 조기 종료하는 문제를 피하기 위함.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
IDEA_FILE="${1:-input/spec-draft.md}"
[ -f "$IDEA_FILE" ] || { echo "$IDEA_FILE 없음 — /market-spec로 먼저 생성"; exit 1; }
IDEA="$(cat "$IDEA_FILE")"; MODEL="${MODEL:-sonnet}"
SKIP=(--dangerously-skip-permissions --model "$MODEL")
# label, prompt, max-turns → trace-run으로 위임(추적 로깅 자동 저장)
run(){ echo ">>> [$1] (turns=${3:-25}) $2" | cut -c1-160
       "$HERE/trace-run.sh" "$1" "$2" "${SKIP[@]}" --max-turns "${3:-25}" \
         || echo "[warn] '$1' 비정상종료(턴소진/조기종료 가능) — 산출물 확인 필요" >&2; }
run constitution "/speckit-constitution 코드품질·테스트우선·보안·성능 원칙" 25
run specify      "/speckit-specify $IDEA" 35
run clarify      "/speckit-clarify" 20
run plan         "/speckit-plan 기존 스택 유지, 표준 구조" 40
run tasks        "/speckit-tasks" 30
run analyze      "/speckit-analyze" 20
echo "== 게이트1: plan/tasks 사람 승인 후 구현 =="
echo "다음: claude -p \"/speckit-implement\" --dangerously-skip-permissions --model $MODEL --max-turns 40"
