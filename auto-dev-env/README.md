# auto-dev-env

아이디어 한 줄을 시장조사·PM명세 → SDD 구현 → 자동검증/CI → PR 자동리뷰·조건부 자동머지까지 거의 자동으로 흐르게 하는 **재사용 가능한 Claude Code 개발환경 스캐폴드**.

> 더 깊은 운영 규칙·실측 교훈은 [CLAUDE.md](CLAUDE.md), 로컬 검증 결과는 [test-evidence/REPORT.md](test-evidence/REPORT.md), 문제 해결은 [../docs/TROUBLESHOOTING.md](../docs/TROUBLESHOOTING.md) 참조.

## 전체 파이프라인

```
[프론트스테이지]        [SDD]                 [검증 게이트]          [백스테이지]
시장조사 → PRD     →   명세→계획→태스크   →   build/test/lint   →   PR 자동리뷰 → 조건부 머지
/market-spec           sdd-headless.sh        ci.yml / Stop훅        pr-review.yml / auto-merge.yml
```

1. **프론트스테이지:** `/market-spec "아이디어"` → 수요·경쟁사·규모 조사 → `input/spec-draft.md`(PRD).
2. **SDD:** `scripts/sdd-headless.sh` → speckit(constitution→specify→clarify→plan→tasks→analyze) 체이닝. 각 단계는 `test-evidence/traces/`에 자동 추적 기록.
3. **검증 게이트:** 로컬 Stop 훅 + CI가 typecheck/lint/test를 강제(false-green 차단). 루트뿐 아니라 `backend/`·`frontend/` 하위 프로젝트도 검사.
4. **백스테이지:** PR 자동리뷰 + 승인·저위험 시에만 자동머지. (GitHub 연동 필요 — 아래 참조)

## 전제(사전 준비)

- **claude** — Claude Code CLI(헤드리스 `claude -p` 사용).
- **uv** — Spec Kit(`specify-cli`) 설치/실행용.
- **인증 / 키:**
  - **로컬 헤드리스는 API 키 불필요** — `claude` 로그인(claude.ai 구독)만으로 `claude -p`가 동작한다.
  - `ANTHROPIC_API_KEY` — **GitHub Actions/CI(클라우드)에서만** 필요(백스테이지 리뷰/머지). GitHub 시크릿으로 등록.
  - `TAVILY_API_KEY` — 선택(리서치 MCP). 없으면 내장 WebSearch로 대체.
  - 키는 환경변수로 주입하고 절대 하드코딩하지 않는다.
- **gh** — GitHub CLI(백스테이지에만 필요). 미설치 시 프론트~검증 레이어는 정상 동작. `scripts/setup.sh`가 설치·`gh auth login`을 안내.
- GitHub 측: branch protection(required CI + 1 approval) 및 "Allow auto-merge" 설정 권장.

## 사용 흐름

```bash
# 0) 부트스트랩(Spec Kit 설치/초기화, gh 안내, 실행권한)
scripts/setup.sh
export TAVILY_API_KEY=...   # 선택

# 1) 프론트: 아이디어 → PRD  (대화형 세션)
claude    # 세션에서:  /market-spec "만들 제품 아이디어"
#   또는 헤드리스:
#   claude -p '/market-spec "아이디어"' --model sonnet --permission-mode acceptEdits

# 2) SDD: 명세→계획→태스크 (게이트1 직전까지 무인). 기본 Sonnet, MODEL로 변경 가능.
scripts/sdd-headless.sh input/spec-draft.md
#   MODEL=opus scripts/sdd-headless.sh input/spec-draft.md

# 3) 구현 (게이트1 승인 후) — skip-permissions 필요(speckit가 Bash mkdir/cp/git 사용).
#    위험명령은 PreToolUse 보안훅이 skip 모드에서도 차단하므로 안전망 유지됨.
claude -p "/speckit-implement" --dangerously-skip-permissions --model sonnet --max-turns 40
#   백엔드 테스트가 DB를 요구하면 먼저:  docker compose up -d postgres
#   무인 구현은 Sonnet 이상 권장(Haiku는 풀스택 완주에 부족 — REPORT.md 참조).

# 4) PR → 자동리뷰(pr-review.yml) → 조건부 자동머지(auto-merge.yml)  ※ GitHub 연동 시
#    로컬 리뷰/머지 보조: scripts/pr-review-merge.sh <PR번호/URL>
```

### 헤드리스 디버깅(권장)
헤드리스 실행이 이상하면 최종 텍스트로 추측하지 말고 추적 로깅을 쓴다:
```bash
scripts/trace-run.sh <label> "/speckit-specify ..." --model sonnet --dangerously-skip-permissions --max-turns 40
# → test-evidence/traces/<label>.jsonl(원본) + .trace.txt(thinking/tool_use/tool_result 렌더)
```

## 2게이트(사람 승인 지점)

- **게이트1 — 계획 승인:** plan/tasks가 나온 뒤 자동으로 구현하지 않는다. 사람이 검토·승인한 뒤에만 `/speckit-implement`.
- **게이트2 — 배포 승인:** 사람의 명시적 승인 없이는 배포로 진행하지 않는다.

## 알려진 제약 / 주의

- **speckit git 확장훅은 비활성화 유지**(`.specify/extensions.yml` 전부 `enabled: false`). 켜면 헤드리스에서 SDD가 깨진다(이유: [../docs/TROUBLESHOOTING.md](../docs/TROUBLESHOOTING.md)).
- **모델**: SDD 체인은 Sonnet OK, 무인 풀 구현은 Sonnet 이상 권장.
- **배포(CD) 보류**: `/deploy` 글루, `deploy.yml`, 카나리/롤백은 이번 범위 밖. 프론트 → SDD → 검증 → CI → 리뷰·머지까지만 다룬다.
