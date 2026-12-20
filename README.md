# claude_auto

Claude Code로 "아이디어 한 줄 → 시장조사·PM 명세 → SDD 구현 → 자동 검증/CI → PR 자동 리뷰·조건부 자동 머지" 흐름을 구성하는 재사용 가능한 개발환경 스캐폴드(`auto-dev-env`)와 관련 조사·문서 아카이브를 모아 둔 저장소입니다.

Last updated: 2026-12-20

## 주요 기능 / 용도

- **`auto-dev-env/`** — Claude Code 내부 기능(권한 모드, hooks, 서브에이전트, 슬래시 명령, MCP, 헤드리스 `claude -p`)으로 4개 레이어를 엮은 개발환경 스캐폴드입니다.
  - **프론트스테이지:** `/market-spec "아이디어"` → `pm-researcher` 서브에이전트가 시장조사 후 `input/spec-draft.md`(PRD) 작성
  - **SDD:** `scripts/sdd-headless.sh` → speckit 체이닝(`constitution → specify → clarify → plan → tasks → analyze`)
  - **검증 게이트:** Stop 훅(`scripts/end-of-turn-check.sh`)과 CI(`.github/workflows/ci.yml`)가 typecheck/lint/test를 강제
  - **백스테이지:** PR 리뷰(`.github/workflows/pr-review.yml`)와 승인+저위험 조건부 자동 머지(`.github/workflows/auto-merge.yml`)
- **`ai-auto-project-dev-2026-archive-2026-06-07/`** — 2026년 AI 자동 프로젝트 개발 관련 조사 아카이브(트렌드, 구현 플레이북, how-to, 벤치마크, 실패 모드 등). 인덱스는 `topics/ai-auto-project-dev-2026/README-인덱스-2026-06.md`입니다.
- **`docs/`** — 구현 계획(`docs/plans/2026-06-07-auto-dev-env.md`)과 트러블슈팅/알려진 이슈(`docs/TROUBLESHOOTING.md`).
- **`auto-dev-env/specs/001-pt-noshow-guard/`** — 스캐폴드 검증에 사용된 예시 명세(`spec.md`, `plan.md`, `tasks.md`, `contracts/` 등).
- **`auto-dev-env/test-evidence/`** — 로컬 검증 보고서(`REPORT.md`)와 헤드리스 실행 트레이스.

## 사용법

아래 명령은 모두 `auto-dev-env/` 디렉터리 기준입니다.

```bash
cd auto-dev-env

# 0) 부트스트랩(Spec Kit 설치/초기화, gh 안내, 실행권한)
scripts/setup.sh
export TAVILY_API_KEY=...   # 선택(리서치 MCP)

# 1) 프론트: 아이디어 → PRD (대화형 세션)
claude    # 세션에서: /market-spec "만들 제품 아이디어"
#   또는 헤드리스:
#   claude -p '/market-spec "아이디어"' --model sonnet --permission-mode acceptEdits

# 2) SDD: 명세→계획→태스크 (게이트1 직전까지 무인). 기본 Sonnet, MODEL로 변경 가능.
scripts/sdd-headless.sh input/spec-draft.md
#   MODEL=opus scripts/sdd-headless.sh input/spec-draft.md

# 3) 구현 (게이트1 승인 후)
claude -p "/speckit-implement" --dangerously-skip-permissions --model sonnet --max-turns 40
#   백엔드 테스트가 DB를 요구하면 먼저: docker compose up -d postgres

# 4) PR → 자동리뷰 → 조건부 자동머지 (GitHub 연동 시)
#    로컬 리뷰/머지 보조: scripts/pr-review-merge.sh <PR번호/URL>
```

헤드리스 실행 디버깅은 추적 로깅으로 합니다.

```bash
scripts/trace-run.sh <label> "/speckit-specify ..." --model sonnet --dangerously-skip-permissions --max-turns 40
# → test-evidence/traces/<label>.jsonl(원본) + .trace.txt(렌더)
```

2개의 사람 승인 지점이 있습니다.

- **게이트1 — 계획 승인:** plan/tasks가 나온 뒤 사람이 검토·승인한 뒤에만 `/speckit-implement`를 실행합니다.
- **게이트2 — 배포 승인:** 배포(CD)는 현재 범위 밖이며, 사람의 명시적 승인 없이 배포하지 않습니다.

## 저장소 구조

```text
claude_auto/
├── .claude/settings.json                 # Claude Code 프로젝트 설정
├── docs/
│   ├── TROUBLESHOOTING.md                # 트러블슈팅 / 알려진 이슈
│   └── plans/2026-06-07-auto-dev-env.md  # 구현 계획
├── ai-auto-project-dev-2026-archive-2026-06-07/
│   ├── .serena/memories/                 # 조사 메모리 백업
│   └── topics/ai-auto-project-dev-2026/  # 인덱스·조사 리포트·research-plan
└── auto-dev-env/
    ├── README.md                         # 스캐폴드 사용 설명
    ├── CLAUDE.md                         # 프로젝트 규칙 / 운영 교훈
    ├── .claude/                          # 에이전트·슬래시명령·speckit 스킬·hooks 설정
    ├── .specify/                         # Spec Kit 템플릿·스크립트·확장 설정
    ├── .github/workflows/                # ci, claude-issue-to-pr, pr-review, auto-merge
    ├── scripts/                          # setup, sdd-headless, trace-run, 게이트/보안 훅 등
    ├── backend/                          # FastAPI 예시 백엔드
    ├── frontend/                         # Next.js 예시 프론트엔드
    ├── specs/001-pt-noshow-guard/        # 예시 명세 산출물
    ├── test-evidence/                    # 로컬 검증 보고서·트레이스
    ├── docker-compose.yml                # postgres/backend/frontend
    └── .env.example                      # 환경변수 예시
```

## 요구사항 / 주의사항

- **도구:** `claude`(Claude Code CLI), `uv`(Spec Kit `specify-cli` 설치/실행용), `bash`, `git`이 필요합니다. GitHub 백스테이지에는 `gh`가 필요하며, 미설치 시에도 프론트~검증 레이어는 동작합니다. CI와 프론트엔드 도구는 Node 20을 사용합니다.
- **인증/키:** 로컬 헤드리스는 `claude` 로그인만으로 동작하며 API 키가 필요 없습니다. `ANTHROPIC_API_KEY`는 GitHub Actions/CI에서만 필요하고, `TAVILY_API_KEY`는 선택(리서치 MCP, 없으면 내장 WebSearch 대체)입니다. 키는 환경변수로 주입하며 하드코딩하지 않습니다. 백엔드/프론트엔드 환경변수 항목은 `auto-dev-env/.env.example`을 참고하세요.
- **GitHub 설정:** 조건부 자동 머지를 쓰려면 branch protection(required CI + 1 approval)과 "Allow auto-merge" 설정이 필요합니다.
- **speckit git 확장 훅:** `.specify/extensions.yml`의 훅은 전부 `enabled: false`로 유지합니다. 켜면 헤드리스에서 SDD가 조기 종료될 수 있습니다(`docs/TROUBLESHOOTING.md` 참조).
- **권한/모델:** 헤드리스 SDD·구현은 `--dangerously-skip-permissions`가 필요하지만 위험 명령은 `scripts/security-check.sh` 훅이 차단합니다. SDD 체인은 Sonnet으로 충분하고, 무인 구현은 Sonnet 이상을 권장합니다. 로컬 검증에서 Haiku로는 전체 구현을 완주하지 못했습니다(`test-evidence/REPORT.md`).
- **자동 커밋 주의:** 헤드리스 구현 에이전트가 `git commit`을 실행할 수 있으므로, 실행 전 자신의 작업을 먼저 커밋/정리하고 실행 후 `git log`로 내용을 확인합니다.
- **루트 `.claude/settings.json`:** `.claude/hooks/*` 스크립트를 참조하지만 해당 훅 파일들은 이 저장소에 포함되어 있지 않습니다.

## 더 읽기

- [auto-dev-env/README.md](auto-dev-env/README.md)
- [auto-dev-env/CLAUDE.md](auto-dev-env/CLAUDE.md)
- [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)
- [auto-dev-env/test-evidence/REPORT.md](auto-dev-env/test-evidence/REPORT.md)
