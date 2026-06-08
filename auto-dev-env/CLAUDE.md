# CLAUDE.md — 자동 개발환경(auto-dev-env)

## 개요

이 저장소는 "아이디어 한 줄 → 시장조사·PM명세 → SDD 구현 → 자동검증/CI → PR 자동리뷰·조건부 자동머지"를 거의 자동으로 흐르게 하는 **재사용 가능한 개발환경 스캐폴드**다. Claude Code 내부 기능(권한모드·hooks·서브에이전트·커스텀 슬래시명령·MCP·헤드리스)으로 4개 레이어를 엮는다. 도구가 없어도 graceful하게 통과하도록 모든 스크립트는 방어적으로 작성한다.

## 4레이어 파이프라인

```
[프론트스테이지]        [SDD]                 [검증 게이트]          [백스테이지]
시장조사 → PRD     →   명세→계획→태스크   →   build/test/lint   →   PR 자동리뷰 → 조건부 머지
/market-spec           sdd-headless.sh        ci.yml / Stop훅        pr-review.yml / auto-merge.yml
(pm-researcher)        (speckit 체이닝)       end-of-turn-check.sh   (code-reviewer)
```

1. **프론트스테이지(시장조사 → 명세):** `/market-spec "아이디어"` → `pm-researcher` 서브에이전트가 수요·경쟁사·규모를 조사해 `input/spec-draft.md`(PRD)를 작성. 코드 작성 금지(명세 단계).
2. **SDD(명세 주도 개발):** `scripts/sdd-headless.sh input/spec-draft.md` → speckit(constitution→specify→clarify→plan→tasks→analyze) 체이닝. 게이트1 직전까지 무인 진행.
3. **검증 게이트:** 로컬 Stop 훅(`end-of-turn-check.sh`)과 CI(`ci.yml`)가 typecheck/lint/test를 강제.
4. **백스테이지(리뷰 → 머지):** PR이 열리면 `pr-review.yml`이 자동 리뷰, `auto-merge.yml`이 승인+저위험 조건에서만 머지.

## 2게이트(사람 승인 지점)

- **게이트1 — 계획 승인:** SDD의 plan/tasks가 나온 뒤 자동으로 구현으로 넘어가지 않는다. 사람이 plan/tasks를 검토·승인한 뒤에만 `/speckit-implement`를 실행한다.
- **게이트2 — 배포 승인:** 배포(CD)는 이번 범위에서 **보류**이며, 어떤 경우에도 사람의 명시적 승인 없이 배포로 진행하지 않는다.

## false-green 금지 (Stop 훅 exit 2)

- "완료/통과"를 거짓으로 주장하는 false-green은 금지한다. Stop 훅 `scripts/end-of-turn-check.sh`는 typecheck/lint/test 실패 시 **exit 2**로 '완료'를 차단한다. 검증이 깨진 채로 턴을 끝내지 말고 수정한다.
- 테스트 삭제, 테스트 무력화, `sys.exit(0)`/하니스 탈출, 의미 없는 통과 등으로 게이트를 우회하지 않는다. 의심 흔적은 `code-reviewer`가 집중 점검한다.

## 헤드리스 운영 주의 (실측 교훈 — 반드시 준수)

- **권한:** 헤드리스 SDD/구현(`claude -p`)은 `--dangerously-skip-permissions`가 필요하다. speckit가 `mkdir`/`cp`/`git` 등 Bash로 산출물을 만드는데 `--permission-mode acceptEdits`는 Bash를 자동승인하지 않아 단계가 **조용히 실패**한다. 위험명령은 skip 모드에서도 PreToolUse 보안훅이 그대로 차단함을 실측 검증했다(안전망 유지).
- **speckit git 확장훅은 비활성화 유지:** `.specify/extensions.yml`의 훅은 전부 `enabled: false` + `auto_execute_hooks: false`로 둔다. 필수 `before_specify`(git.feature) 훅이 중첩 `Skill` 호출을 유발하면, 헤드리스에서 부모 명령(specify)이 `spec.md` 생성 전에 **조기 종료**한다(실측, RESULT/success turns=7). 훅을 켜지 말 것.
- **헤드리스 디버깅은 추적 로깅으로:** 최종 텍스트만 보고 원인을 추측하지 말 것. `scripts/trace-run.sh <label> "<프롬프트>" <flags>`로 stream-json 전체(thinking/text/tool_use/tool_result)를 `test-evidence/traces/`에 남겨 근거로 진단한다. `sdd-headless.sh`는 각 단계를 이 스크립트로 자동 기록한다.
- **모델 선택:** SDD 체인(명세~태스크)은 Sonnet이면 충분. **전체 구현을 Haiku로 돌리면 부족**하다(태스크 원장 미갱신·lint 다수 위반 실측) → 무인 구현은 Sonnet 이상 권장.
- **백엔드 테스트 그린:** Postgres 등 인프라가 필요하면 `docker compose up -d postgres`로 띄운 뒤 게이트를 통과시킨다. 게이트(`end-of-turn-check.sh`)는 루트뿐 아니라 `backend/`·`frontend/` 하위 프로젝트(pytest/vitest)도 검사한다.
- **에이전트 자동 커밋 주의:** skip-permissions 헤드리스 구현 에이전트는 스스로 `git commit`을 실행할 수 있고(보안훅은 `git commit`을 막지 않는다), `git add -A`로 **사용자의 미커밋 작업까지 한 커밋에 쓸어담아** 메시지가 오해를 부를 수 있다(실측: 인프라 편집이 "implement Phase N" 커밋에 섞임). **헤드리스 구현을 돌리기 전 자신의 작업을 먼저 커밋/정리**하고, 끝난 뒤 `git log`로 무엇이 커밋됐는지 확인하라.

## 디렉토리 가이드

- `.claude/settings.json` — 권한 plan 모드 + hooks 3종(PostToolUse 포맷/린트, Stop 거짓완료 차단, PreToolUse 위험명령 차단).
- `.claude/agents/` — `pm-researcher`(프론트: 시장조사→PRD), `code-reviewer`(백: 코드리뷰).
- `.claude/commands/market-spec.md` — 프론트 슬래시명령.
- `.specify/memory/constitution.md` — 개발 헌법 시드(`specify init`/`/speckit-constitution`이 갱신할 수 있음).
- `.github/workflows/` — `ci.yml`, `claude-issue-to-pr.yml`, `pr-review.yml`, `auto-merge.yml`.
- `scripts/` — `setup.sh`(부트스트랩), `end-of-turn-check.sh`(Stop 훅, 폴리레포 검사), `format-lint.sh`(PostToolUse), `security-check.sh`(PreToolUse), `sdd-headless.sh`(SDD 체이닝, 추적 로깅 내장), `trace-run.sh`(헤드리스 stream-json 완전추적 로깅), `pr-review-merge.sh`(리뷰+조건부 머지), `ralph.sh`(거짓완료 방지 루프).
- `input/` — `/market-spec` 산출물(`spec-draft.md`) 위치.
- `test-evidence/` — 로컬 테스트 증거. `REPORT.md`(결과 보고서) + `traces/*.jsonl`(원본)·`*.trace.txt`(렌더).
- `.specify/extensions.yml` — speckit 확장훅(전부 비활성화 유지; 위 "헤드리스 운영 주의" 참조).
- `.mcp.json` — Tavily MCP(선택; 키 없으면 내장 WebSearch로 대체).

## 커밋 규칙

- 의미 단위·소단위로 커밋한다(한 커밋 = 한 논리적 변경). 거대한 뭉치 커밋 금지.
- 메시지는 명령형 요약(예: `feat: …`, `fix: …`, `chore: …`)으로 작성한다.
- 검증(typecheck/lint/test)이 통과한 상태에서만 커밋한다. 비밀키는 절대 커밋하지 않는다(`${ENV}` 참조).

## blind merge 금지

- 리뷰·검증을 거치지 않은 무분별한 머지(blind merge)는 금지한다. 자동머지는 **승인됨 + 저위험(소규모 변경)** 조건을 모두 만족할 때만 허용되며, 그 외에는 사람 리뷰로 라우팅한다. branch protection(required CI + 1 approval)을 전제로 한다.

<!-- SPECKIT START -->

For additional context about technologies to be used, project structure,
shell commands, and other important information, read the current plan
at [specs/001-pt-noshow-guard/plan.md](specs/001-pt-noshow-guard/plan.md)

<!-- SPECKIT END -->
