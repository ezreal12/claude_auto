---
description: 아이디어 한 줄 → 시장조사·검증 → input/spec-draft.md(PRD) 생성
argument-hint: "[제품 아이디어]"
allowed-tools: Read, Write, WebSearch, WebFetch, Glob, Grep, Task
---
# 시장조사 → PM 명세 (프론트스테이지)
아이디어: $ARGUMENTS

1. pm-researcher 서브에이전트(또는 병렬 리서치 3개: 수요·경쟁사·규모)를 디스패치.
2. 가능 시 startup-business-analyst:market-sizing-analysis / :competitive-landscape / deep-research 스킬 활용.
3. 결과 종합 → input/spec-draft.md 에 PRD 작성(문제·타깃·기능 P0~P3·EARS 요구·비목표·리스크·성공지표).
4. 마지막에 안내 출력: 다음 단계 → /speckit-specify 또는 scripts/sdd-headless.sh input/spec-draft.md
주의: 코드 금지(명세 단계), 출처/가정 병기.
