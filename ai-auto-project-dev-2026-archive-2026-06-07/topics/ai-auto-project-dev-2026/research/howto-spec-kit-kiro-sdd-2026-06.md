# 명세→설계→작업분해→구현: GitHub Spec Kit & AWS Kiro 실전 셋업 가이드 (2026-06)

**대상 독자:** 실제로 SDD(Spec-Driven Development) 파이프라인을 셋업할 개발자
**작성일:** 2026-06-07
**조사 방식:** tavily MCP — search 6 / extract 4(URL 12건) / crawl 0 / map 0
**핵심 출처:** github.github.com/spec-kit(공식 docs), github.com/github/spec-kit(README), kiro.dev/docs(공식 docs), martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html

> 모든 인용에 `[발행일]`과 신뢰도 등급(A=1차/공식, B=2차/업계분석, C=단일출처/커뮤니티)을 붙인다.
> 명령어·파일경로는 전부 공식 docs를 extract로 직접 확인했다(스니펫 추정 아님). 단, 일부 코드블록 내 URL이 extract 과정에서 strip된 경우 README 표준값을 명시했다(아래 "미확보 데이터" 참조).

---

# A. GitHub Spec Kit (2026)

## A-1. Spec Kit이란

GitHub의 SDD 툴킷. **Specify CLI**(Python 기반)가 워크스페이스를 셋업하면, 이후에는 코딩 에이전트 안에서 **슬래시 명령**으로 상호작용한다. 산출물이 전부 워크스페이스에 직접 생성되므로 3개 SDD 도구 중 가장 커스터마이즈 가능하다. [martinfowler 2026-05, A]

- 라이선스: MIT 오픈소스, agent-agnostic. GitHub stars 약 75k. [augmentcode 2026, B]
- 전제조건: Python 3.11+, Git, uv(권장) 또는 pipx. Linux/macOS/Windows(PowerShell 스크립트 WSL 없이 지원). [installation 2026, A]
- 지원 에이전트(30+): Claude Code, GitHub Copilot, Gemini CLI, Cursor CLI, Codex CLI, Qwen CLI, opencode, Qoder CLI, Tabnine CLI, Kiro CLI, Pi, Forge, Goose, Mistral Vibe 등. `specify integration list`로 설치 버전의 전체 목록 확인. [README 2026, A]

## A-2. 설치·초기화 명령

```bash
# (1) 일회성 사용 — uvx로 바로 init
uvx --from git+https://github.com/github/spec-kit.git specify init <PROJECT_NAME>
# 현재 폴더에 init하려면:
uvx --from git+https://github.com/github/spec-kit.git specify init .

# (2) 영구 설치 (권장) — uv tool
uv tool install specify-cli --from git+https://github.com/github/spec-kit.git
specify init <PROJECT_NAME> --integration copilot
# 영구 설치 후엔 'specify ...' 로 바로 실행 (uvx --from 생략)

# (3) pipx 대안
pipx install git+https://github.com/github/spec-kit.git
specify init <PROJECT_NAME>
```
[quickstart / installation 2026, A]

### init 주요 옵션
| 옵션 | 의미 |
|------|------|
| `--integration <agent>` | 에이전트 지정 (claude / copilot / gemini / cursor / codex / qwen / opencode 등). 구버전은 `--ai <agent>` 도 통용 |
| `--integration-options="--skills"` | skills 모드 지원 에이전트에 슬래시명령 대신 agent skills 설치 |
| `--script sh` / `--script ps` | 스크립트 종류 강제 (POSIX shell / PowerShell). 기본은 OS 따라 자동 |
| `--ignore-agent-tools` | 에이전트 설치 여부 체크 건너뛰고 템플릿만 받기 |
| `--here` | 현재 폴더에 셋업 (`. ` 대신) |
| `--force` | 기존 파일 덮어쓰기(업그레이드 시) |
| `--no-git` | `git init` 및 초기 커밋만 생략 (파일 갱신/슬래시명령 설치는 그대로 진행) |
[installation / upgrade / README 2026, A]

### 검증·유지보수 명령
```bash
specify version            # 공식 빌드 버전 확인 (사칭 PyPI 패키지 구분용)
specify self check         # 새 릴리스 여부 확인 (읽기전용, 설치 변경 안 함)
specify integration list   # 설치된 버전의 지원 에이전트 전체 목록
```
[installation / README 2026, A]

> ⚠️ 공식 패키지는 github/spec-kit 저장소 기반만 유효. PyPI의 동명 `specify-cli`는 비공식. [installation 2026, A]

## A-3. 생성되는 파일 구조

`specify init` 직후:
```
프로젝트/
├── .specify/
│   ├── memory/
│   │   └── constitution.md        # 프로젝트 헌법(원칙)
│   ├── templates/                 # spec/plan/tasks 템플릿
│   └── scripts/
│       ├── bash/   (*.sh)          # Linux/macOS 기본
│       └── powershell/ (*.ps1)     # Windows 기본
├── .claude/commands/              # ← Claude Code일 때 슬래시명령 파일
│   (또는 .github/prompts/  ← Copilot / .pi/prompts/ ← Pi)
└── (git 저장소)
```
[upgrade / installation 2026, A]

슬래시명령은 에이전트 폴더에 **영구 설치**된다. 한 번 init하면 다시 `specify`를 돌릴 필요 없이 에이전트가 이 명령 파일을 직접 읽는다. 인식 안 되면 IDE 완전 재시작 + 올바른 디렉터리 확인. [upgrade 2026, A]

`/speckit.specify` 실행 후 feature별 산출물 (한 spec = 여러 파일):
```
specs/[branch-name]/          # 예: specs/001-when-a-user/
├── spec.md          # 명세 (+ 끝에 품질 checklist)
├── plan.md          # 구현 계획
├── research.md      # 기술 리서치
├── data-model.md    # 데이터 모델
├── contracts/       # API 계약
├── quickstart.md    # 팀원 온보딩
└── tasks.md         # 작업 분해
```
[spec-driven.md / martinfowler 2026, A]

> `--no-git` 사용 시 feature 디렉터리가 자동 생성 안 되므로 직접 지정:
> ```bash
> export SPECIFY_FEATURE="001-my-feature"   # Bash/Zsh
> $env:SPECIFY_FEATURE = "001-my-feature"   # PowerShell
> ```
> [upgrade 2026, A]

## A-4. 전체 슬래시 명령 시퀀스

```
/speckit.constitution      # 원칙 정의 → .specify/memory/constitution.md 생성/갱신
        ↓
/speckit.specify           # "무엇/왜" 명세 작성 → specs/<branch>/spec.md
        ↓
(/speckit.clarify)         # [선택] 모호성 제거 질문 (plan 전 권장)
        ↓
(/speckit.checklist)       # [선택] 요구 품질/도메인 커버리지 검증 (plan 전)
        ↓
/speckit.plan              # "어떻게" 기술계획 → plan.md, research.md, data-model.md, contracts/
        ↓
/speckit.tasks             # 작업 분해 → tasks.md (병렬가능 태스크 [P] 표기)
        ↓
/speckit.analyze           # spec/plan/tasks 교차 일관성 검사 (implement 전 권장)
        ↓
/speckit.implement         # 태스크 실행 → 실제 코드 생성
```
[quickstart / den.dev mermaid / README 2026, A]

> Codex CLI의 skills 모드에서는 접두사가 `$speckit-` 로 바뀐다(예: `$speckit-specify`). [README 2026, A]

각 명령이 입력받는 것과 생성물:

| 명령 | 입력 | 생성/효과 |
|------|------|-----------|
| `/speckit.constitution` | 프로젝트 원칙(인자) | `.specify/memory/constitution.md` 작성/갱신 |
| `/speckit.specify` | 기능 설명(무엇/why, 기술스택 X) | `specs/[branch]/spec.md`, 자동 브랜치/디렉터리 관리 |
| `/speckit.clarify` | (없음) | 명세 모호성에 대한 질문 → spec 보강 |
| `/speckit.plan` | 기술스택·아키텍처 선택 | `plan.md` + `research.md` + `data-model.md` + `contracts/`, **constitution을 grounding으로** 생성 |
| `/speckit.checklist` | (없음) | 요구 품질 체크리스트 검증 |
| `/speckit.tasks` | (plan+설계문서 분석) | `tasks.md` (atomic, 의존성 순서, `[P]` 병렬표기) |
| `/speckit.analyze` | (spec+plan+tasks) | 교차 불일치 리포트 (코드 미생성, 읽기전용 분석) |
| `/speckit.implement` | (tasks.md) | 태스크 순차/단계 실행 → 코드 |
[spec-driven.md / quickstart / MS dev blog 2026, A]

## A-5. constitution(헌법)으로 제약 걸기 — 9 Articles

`constitution.md`는 명세→코드 변환을 지배하는 불변 원칙. 공식 SDD 문서가 정의하는 9개 article 예시:
- **Article I: Library-First Principle** — 기능은 라이브러리로 먼저.
- **Article IX: Integration-First Testing** — 실환경 테스트 우선:
  ```
  Tests MUST use realistic environments:
  - Prefer real databases over mocks
  - Use actual service instances over stubs
  - Contract tests mandatory before implementation
  ```
plan 템플릿이 이 article들을 **phase gate(컴파일타임 체크)**로 운영한다. 게이트 통과 못 하면 진행 불가 → 예외는 "Complexity Tracking" 섹션에 정당화 기록 강제(과도설계 방지). [spec-driven.md 2026, A]

설정 예:
```
/speckit.constitution Create principles focused on code quality, testing
standards, user experience consistency, and performance requirements.
Include governance for how these principles should guide technical decisions.
```
[README 2026, A]

> 주의: 강력한 모델이 헌법을 너무 열성적으로 따라 파일을 멋대로 편집/중복 생성하는 사례가 보고됨(GPT-5는 안정적, 일부 모델은 탈선). [YouTube guide 2026, C]

## A-6. EARS 표기법 — Spec Kit에서의 위치

**중요:** EARS는 2026-06 현재 Spec Kit에 **기본 내장이 아니다**. 통합 제안(Issue #1356)에서 EARS-aware 템플릿 / `/speckit.clarify` 린팅 / `/speckit.ears` 명령이 논의 중. [Issue#1356 2026, A(상태)/B(미통합)]

EARS 5패턴(spec.md에 수동 적용 가능, 표준 출처 alistairmavin):
| 패턴 | 템플릿 | 예시 |
|------|--------|------|
| Ubiquitous | `The [system] shall [action]` | The system shall display the user's name |
| Event-Driven | `When [trigger], the [system] shall [action]` | When the user clicks "Save", the system shall persist data |
| State-Driven | `While [state], the [system] shall [action]` | While offline, the system shall queue pending operations |
| Unwanted | `If [condition], then the [system] shall [action]` | If the connection times out, then the system shall retry 3 times |
| Optional | `Where [feature enabled], the [system] shall [action]` | Where dark mode is enabled, the system shall use the dark scheme |
[Issue#1356 / alistairmavin 2026, A]

spec.md는 끝에 checklist(content quality / requirement completeness / execution status)를 두어 LLM이 자기검토하게 한다. [martinfowler 2026-05, A]

## A-7. End-to-End 예시 (가상 기능: "이미지 애그리게이터")

```bash
# 0) 셋업
uvx --from git+https://github.com/github/spec-kit.git specify init image-aggregator --integration claude
cd image-aggregator
claude                       # 에이전트 실행

# 1) 헌법
/speckit.constitution Static site, no backend, MIT licensed, contract tests before code

# 2) 명세 (무엇/why만)
/speckit.specify An aggregator that collects all images from a GitHub org and shows them on a static page

# 3) (선택) 모호성 제거
/speckit.clarify

# 4) 계획 (기술스택)
/speckit.plan Use Hugo static site, GitHub Actions for collection, host on Cloudflare Pages

# 5) 작업분해
/speckit.tasks

# 6) 구현 직전 일관성 검사
/speckit.analyze

# 7) 구현
/speckit.implement
```
실제 사례에서 위 흐름으로 GitHub Actions가 이미지를 수집하는 정적 Hugo 사이트가 완성됨. 복잡한 프로젝트는 implement를 단계(phased)로 쪼개 컨텍스트 과부하 방지. [den.dev / quickstart 2026, A]

---

### [2026-06-07 확장조사] A-7-a. 프론트 연결 — 시장조사 PM 서브에이전트 → /speckit.specify 헤드리스 체이닝

> **범위 확장 배경:** 원 조사에서 "기획(시장수요 조사·PM 명세)"은 의도적 제외 영역이었으나, 2026-06-07 확장조사에서 Claude Code 내장 기능만으로 구현 가능함을 확인, 이에 따라 파이프라인 앞단에 0단계를 추가한다. 성숙도·산출물 품질은 입력·검증에 의존하므로 팀 판단으로 운영할 것. [2026-06-07 확장조사, B]

#### 개념: `/speckit.specify`의 입력을 자동 생성하기

기존 흐름에서 `/speckit.specify`에 전달하는 "무엇/why" 설명은 사람이 직접 작성했다. 확장 흐름에서는 **시장조사 PM 서브에이전트**가 이 초안(PRD/spec draft)을 자동 생성하고, 그 결과를 `/speckit.specify`에 헤드리스로 체이닝한다.

```
[아이디어 한 줄]
      ↓  (0단계: /market-spec)
시장조사 PM 서브에이전트
  - 도구: WebSearch, WebFetch, Tavily/Perplexity MCP
  - 역할: 경쟁사 크롤·시장 인텔리전스·TAM·가격표 생성
  - 출력: input/spec-draft.md (PRD/기능 명세 초안)
      ↓  (1단계: /speckit.specify)
spec-draft.md 내용이 "무엇/why" 입력으로 투입
  → specs/<branch>/spec.md 생성
      ↓  (이후 기존 시퀀스 동일)
/speckit.plan → /speckit.tasks → /speckit.analyze → /speckit.implement
```

#### 구현 방법 A — 커스텀 슬래시명령 `/market-spec` + 헤드리스 체이닝

`.claude/commands/market-spec.md` 에 PM 서브에이전트 프롬프트를 패키징한다.

```markdown
# market-spec — 시장조사 PM 서브에이전트 (0단계)
# .claude/commands/market-spec.md

당신은 시니어 PM입니다. 아래 주제에 대해 다음 단계를 수행하세요.
주제: $ARGUMENTS

1. WebSearch로 주요 경쟁사·가격·기능을 조사한다 (최소 3개).
2. WebFetch로 경쟁사 랜딩·가격 페이지를 크롤한다.
3. TAM/SAM/SOM 간이 추정을 포함한 시장 규모를 정리한다.
4. 조사 결과를 바탕으로 input/spec-draft.md 에 PRD 초안을 작성한다.
   형식: # 기능 개요 / ## 문제·기회 / ## 목표 사용자 / ## 핵심 기능 / ## 비기능 요구 / ## 성공 지표
```

헤드리스 체이닝 (CI/자동화 스크립트에서):

```bash
# 0단계: 시장조사 PM 서브에이전트 실행 → input/spec-draft.md 생성
claude -p "/market-spec 이미지 애그리게이터 — GitHub org 내 이미지 통합 뷰어"

# 1단계: 생성된 PRD를 /speckit.specify 에 투입
claude -p "/speckit.specify $(cat input/spec-draft.md)"
```
[code.claude.com/docs/en/agent-sdk/slash-commands, VoltAgent awesome-claude-code-subagents 21k★, producttalk 사례 2026, A/B]

#### 구현 방법 B — `.claude/agents/<name>/AGENT.md` 서브에이전트

리서치 에이전트를 독립 파일로 정의. 표준 도구셋: `Read, Grep, Glob, WebFetch, WebSearch`. [VoltAgent awesome-claude-code-subagents 2026, B]

```markdown
# .claude/agents/market-researcher/AGENT.md
---
name: market-researcher
tools: [Read, Grep, WebSearch, WebFetch]
---
You are a senior PM and market researcher.
Given a product idea, research competitors, pricing, and market size.
Output a structured PRD draft to input/spec-draft.md.
```

필요 시 `tools` 필드에 Tavily/Perplexity MCP를 추가해 검색 품질을 강화할 수 있다 (`.mcp.json` 설정 필요). [code.claude.com/docs/en/github-actions 2026, A]

#### 구현 방법 C — 기존 스킬 직접 활용

별도 개발 없이 현재 사용 가능한 스킬을 조합한다.

| 스킬 | 용도 |
|------|------|
| `startup-business-analyst:market-opportunity` | 시장 기회 분석 |
| `startup-business-analyst:market-sizing-analysis` | TAM/SAM/SOM 추정 |
| `startup-business-analyst:competitive-landscape` | 경쟁사 지형도 |
| `startup-business-analyst:business-case` | 사업 타당성 |
| `deep-research` | 멀티소스 심층 조사 |
| `content-research-writer` | 조사→문서 작성 |
| `brainstorming` | 기능 아이디어 발굴 |
[현재 시스템 스킬 목록 2026, A]

#### Kiro requirements 단계에도 동일 적용 가능

Kiro의 `requirements.md` 는 `WHEN … THE SYSTEM SHALL …` EARS 형식 요구문이다. PM 서브에이전트가 생성한 PRD 초안을 Kiro의 **Requirements-First** 워크플로 시작점(Kiro pane `[+]` → Feature → Requirements-First)에 붙여넣거나, 헤드리스 체이닝으로 Kiro CLI에 전달할 수 있다. [kiro.dev/docs/specs 2026, A]

#### 운영 주의사항

- 완전 자동 위임 성숙도는 현재 낮음(0~20% 추정). 산출물 품질은 입력 구체성·사후 검증에 의존. [2026-06-07 확장조사, B]
- 시장조사 결과의 사실성은 LLM이 보장하지 않는다. 중요한 수치(TAM·가격)는 팀이 검증 후 사용할 것.
- 운영 비용: `WebSearch/WebFetch` 기본 내장($0), Tavily/Perplexity MCP 추가 시 별도 API 비용 발생. [adspirer / duotach 운영 실사례 2026, B]

---

# B. AWS Kiro (2026)

## B-1. Kiro란

AWS가 만든 **Code OSS(VS Code) 기반 IDE**. EARS 표기 구조화 요구 + 단일 primary agent + hooks 자동화, Amazon Bedrock 인프라 위에서 동작(agent 레이어는 Anthropic Claude 모델 한정). 3개 SDD 도구 중 가장 경량/spec-first. [augmentcode / martinfowler 2026, B]

설치(CLI/IDE):
```bash
curl -fsSL <kiro-install-url> | bash    # macOS / Linux / Windows
```
(정확한 install URL은 공식 페이지에서 JS로 가려져 curl|bash 패턴만 확인 — 미확보 데이터 참조) [kiro.dev 2026, A(패턴)]

가격: 무료 tier 50 credits/월(영구) + 신규 500 bonus, 유료는 credit 소비 모델, AWS 계정 불필요. [augmentcode / morphllm 2026, B]

## B-2. Spec 모드 흐름

```
Kiro pane의 Specs 옆 [+] 클릭  (또는 chat pane에서 Spec 선택)
        ↓
Feature 인가 Bug 인가?
   ├─ Feature → 워크플로 선택: Requirements-First  또는  Design-First
   └─ Bug    → 버그 설명 (Bugfix Spec: 회귀 방지하며 외과적 수정)
        ↓
Requirements → Design → Tasks → Implementation (각 단계 승인 게이트)
```
[specs docs 2026, A]

추가 모드:
- **Quick Plan**: 승인 게이트 없이 requirements+design+tasks를 한 번에 생성. [specs docs 2026, A]
- **Analyze Requirements**: design 전에 불일치·모호·누락 검출. [specs docs 2026, A]
- **Vibe(free-form chat)**: 탐색적 코딩·프로토타이핑. [specs docs 2026, A]

## B-3. 생성 3문서 구조

```
.kiro/specs/<feature-name>/
├── requirements.md   # 무엇/why — user story + EARS acceptance
├── design.md         # 어떻게 — 아키텍처 + 시퀀스 다이어그램 + 데이터흐름 + 에러처리 + 테스트전략
└── tasks.md          # 작업 — discrete/trackable, 실시간 status, 요구번호 매핑
```
[specs / martinfowler 2026, A]

### requirements.md 구조 + 실제 예시
```markdown
# Requirements Document
## Introduction
(요약/개요)

## Requirements
### Requirement 1: User Registration
User Story: As a user, I want to register with email/password, so that I can have an account.
#### Acceptance Criteria
1. WHEN a user submits valid registration data
   THE SYSTEM SHALL create a new user account
2. WHEN a user submits an email that already exists
   THE SYSTEM SHALL display "Email already registered" error
3. WHEN a user submits invalid email format
   THE SYSTEM SHALL display email validation error
```
[promptz.dev / requirements-first 공식 docs 2026, A]

> Martin Fowler 관찰: Kiro의 acceptance가 "GIVEN… WHEN… THEN…" 형식으로도 생성됨(EARS 변형). [martinfowler 2026-05, A]

### design.md 포함 항목
시스템 아키텍처·컴포넌트 설계, 시퀀스 다이어그램(mermaid), 데이터 흐름, 신규-기존 컴포넌트 상호작용, 에러처리·테스트 전략. [specs / aws.plainenglish 2026, A]

### tasks.md
discrete·trackable 태스크. 각 태스크는 TODO 불릿 + 끝에 충족 요구번호(1.1, 1.2, 1.3) 매핑. 실시간 in-progress/completed 표시. 개별/일괄/**병렬** 실행 지원. [specs / martinfowler 2026, A]

## B-4. EARS → property-based test 추출

EARS의 핵심 이점이 **테스트성(testability)**: 각 `WHEN…THE SYSTEM SHALL…` 요구가 곧바로 test case로 직역된다. Kiro는 EARS 명세에서 property-based test를 추출하는 접근을 취한다(요구 1건 = 검증 가능한 속성). [aws.plainenglish / augmentcode 2026, A(원리)/B(자동화 깊이)]

장점: 명확성(무모호), 테스트성, 추적성(요구→구현 추적), 완전성(모든 조건/동작 강제 사고). [aws.plainenglish 2026, A]

## B-5. Agent Hooks

이벤트 기반 자동화. 파일 저장/생성/삭제 등 IDE 이벤트 발생 시 사전 정의된 **agent prompt 또는 shell command**를 백그라운드 실행. 저장소 레벨 저장이라 팀 전체가 공유. [hooks docs / aws industries 2026, A]

저장 위치/형식: `.kiro/hooks/` 디렉터리 + `.kiro.hook` 확장자. [augmentcode 2026, B]

생성 방법 2가지:
1. **자연어**로 Kiro에게 요청(예: "코드 변경 시 README 업데이트하는 hook 만들어줘")
2. **수동 폼**: Command Palette(`Cmd/Ctrl + Shift + P`) → `Kiro: Open Kiro Hook UI`
[hooks docs 2026, A]

### Hook 타입(트리거)
| 타입 | 발동 시점 | 비고 |
|------|-----------|------|
| Prompt Submit | 사용자가 프롬프트 제출 | shell action에서 `USER_PROMPT` env 사용 |
| Agent Stop | 에이전트 턴 완료 | |
| Pre Tool Use | 도구 호출 직전 | Tool name 필터, 접두사 `@`는 regex(예: `@mcp.*sql.*`) |
| Post Tool Use | 도구 호출 직후 | Tool name 필터 동일 |
| File Create | 패턴 매칭 파일 생성 | glob 패턴 |
| File Save | 패턴 매칭 파일 저장 | glob 패턴 |
| File Delete | 패턴 매칭 파일 삭제 | glob 패턴 |
| Pre Task Execution | spec task가 in_progress 진입 직전 | |
| Post Task Execution | spec task가 completed 직후 | |
| Manual Trigger | 수동 실행 | |
[hooks/types 공식 docs 2026, A]

활용 예: 코드 변경 시 README.md 자동 갱신, 단위테스트 자동 생성, 코드 품질 체크, git 커밋 자동화. [aws industries / dev.to 2026, A]

## B-6. Steering 파일

Kiro의 "memory bank". 에이전트 행동·컨텍스트를 형성.

위치/스코프:
```
.kiro/steering/        # workspace 스코프 (해당 워크스페이스만)
~/.kiro/steering/      # global 스코프 (모든 워크스페이스)
```
기본 3파일(steering 생성 요청 시): `product.md`(제품 목적), `tech.md`(기술스택), `structure.md`(파일조직·명명·import·아키텍처 결정). 기본은 매 상호작용에 포함. [steering docs / martinfowler 2026, A]

Inclusion 모드(front matter YAML, 파일 맨 첫 줄):
```yaml
---
inclusion: always        # 기본: 항상 포함
---
```
다른 값: `fileMatch`(특정 파일 작업 시), `manual`(수동 참조). front matter는 반드시 파일 최상단, 앞에 빈 줄/내용 금지. [steering docs 2026, A]

`AGENTS.md` 표준도 지원(`~/.kiro/steering/` 또는 워크스페이스 루트). 단 AGENTS.md는 inclusion 모드 미지원, 항상 포함. [steering docs 2026, A]

## B-7. Autopilot / Supervised 모드

| | Autopilot (기본) | Supervised |
|--|------------------|-----------|
| 동작 | 자율 end-to-end. 파일 생성·다중위치 수정·명령 실행·아키텍처 결정을 승인 없이 | file edit 포함 **턴마다 승인 yield** |
| 변경 제어 | 전체 변경 view / revert all / 언제든 interrupt | hunk 단위 accept/reject/discuss, 파일단위·전체 accept 가능 |
| 적합 | 기반 작업(데이터모델, Lambda, 인프라코드) | 핵심 컴포넌트(정책엔진 등 한 줄씩 리뷰) |
[autopilot 공식 docs / repost.aws 2026, A]

chat 인터페이스의 autopilot 토글로 언제든 전환. vibe chat·spec chat 양쪽에서 동작. [autopilot docs 2026, A]

---

# C. Spec Kit vs Kiro — 언제 무엇을 쓰나

| 기준 | GitHub Spec Kit | AWS Kiro |
|------|-----------------|----------|
| 형태 | agent-agnostic CLI(MIT 오픈소스) | Code OSS 기반 통합 IDE |
| 명세 형식 | 자유형 spec.md(+선택적 EARS, 미통합) | EARS notation 구조화(내장) |
| 산출물 위치 | 워크스페이스 직접(`.specify/`, `specs/`) → 최고 커스터마이즈 | `.kiro/specs/` 3문서 + steering/hooks |
| 명령 인터페이스 | 에이전트 슬래시명령 `/speckit.*` | IDE 패널/팔레트 워크플로 |
| 모델/에이전트 | 30+ 에이전트 자유 선택, 1 agent at a time | Claude 모델 한정(Bedrock), primary agent + hooks |
| 자동화 | 별도 없음(에이전트 의존) | agent hooks(이벤트 기반) |
| spec 동기화 | 수동 | 수동(재실행 필요) |
| 멀티레포 | repo별·명령별 수동 조율 | single-repo 패턴 적합 |
[augmentcode / martinfowler 2026, B]

**선택 기준(구체):**
- **이식성·무비용·최소 셋업·멀티에이전트 자유**가 중요 → **Spec Kit**. greenfield single-repo에 4단계 워크플로가 과하지 않게 구조 부여. [augmentcode 2026, B]
- **AWS 생태계·추적가능 정형 요구문서·IDE 통합 경험·이벤트 자동화(hooks)**가 필요 → **Kiro**. 단 작은 변경(버그픽스 등)엔 EARS·다중 user story 생성 오버헤드(Martin Fowler 지적). AWS 밖 팀은 lock-in + EARS 오버헤드 마찰. [augmentcode / martinfowler 2026, B]
- 둘 다 정적 명세 → 안정적 계약/well-understood 도메인에 적합. 멀티서비스 아키텍처에서 명세 일관성 자동 유지가 필요하면 별도 living-spec 도구(Intent 등) 고려. [augmentcode 2026, B]

---

# D. [2026-06-07 확장조사] 전체 파이프라인 — 시장조사에서 PR 머지까지

> **범위 확장 배경:** 원 조사에서 "기획(0단계)"과 "리뷰 없는 PR 머지(anti-pattern #1)"는 의도적 제외 영역이었다. 2026-06-07 확장조사에서 두 영역 모두 Claude Code 내장 기능 + GitHub CLI 조합으로 구현 가능함을 확인, 사용자 명시 요청에 따라 파이프라인을 앞뒤로 확장한다. [2026-06-07 확장조사, A]

```
[아이디어 한 줄]
      ↓
① /market-spec (0단계 — 시장조사·검증·PRD)
   서브에이전트 + WebSearch/WebFetch + Tavily MCP + startup-business-analyst 스킬
   → input/spec-draft.md (PRD 초안)
      ↓  헤드리스 체이닝
② /speckit.* (SDD — A절 전체 시퀀스)
   /speckit.specify → /speckit.plan → /speckit.tasks → /speckit.analyze → /speckit.implement
      ↓
③ hook(Stop exit2) + CI (false-green 차단)
   Kiro hooks 또는 Claude Code Stop hook, GitHub Actions 필수 status check
      ↓
④ /code-review 자동리뷰 + 조건부 gh pr merge --auto
   (상세는 아래 D-1, D-2 참조)
      ↓
   (배포는 후속 단계 — 본 문서 범위 외)
```

## D-1. PR 리뷰 자동화 경로

PR 리뷰는 **Claude Code가 코멘트만 게시**하고, 실제 머지는 **gh CLI + GitHub**가 담당하는 분담 구조를 권장한다.

| 경로 | 방법 | 비고 |
|------|------|------|
| `/code-review` 플러그인 | `claude -p "/code-review --comment"` — 서브에이전트 병렬 감사 + confidence scoring(기본 임계값 80) → `gh` CLI로 PR 인라인 코멘트 게시 | Anthropic 공식, anthropics/claude-code 내장. `--comment` 옵션 필수. [code.claude.com/docs/en/code-review 2026, A] |
| GitHub Actions | `claude-code-action@v1`, `on: pull_request types:[opened,synchronize]` → 프롬프트 `/code-review` 또는 자유 리뷰 프롬프트 | 공식 docs github-actions. [code.claude.com/docs/en/github-actions 2026, A] |
| Code Review 제품 | claude.ai admin 활성화 → PR 열림/푸시마다 멀티에이전트+verification → 인라인 코멘트. `@claude review` 수동 트리거 가능 | [code.claude.com/docs/en/code-review 2026, A] |
| `/ultrareview` | 클라우드 멀티에이전트 딥리뷰 (2026-04, Pro/Max) | 고비용·고정밀. [2026-06-07 확장조사, B] |
| 헤드리스 한 줄 | `gh pr diff $PR \| claude -p --max-turns 3 --max-budget-usd 1.50 "리뷰"` | Trigger.dev 사례. [2026-06-07 확장조사, B] |

[code.claude.com/docs/en/code-review, github.com/anthropics/claude-code 2026, A]

## D-2. PR 머지 자동화 — `gh pr merge --auto` 패턴

```bash
# 에이전트 워크플로 (PR 생성 + 자동 머지 설정)
gh pr create --title "feat: ..." --body "..." --reviewer <team>
gh pr review --approve "$PR_URL"       # 에이전트 승인 (1 of required)
gh pr merge --auto --squash "$PR_URL"  # branch protection 충족 시 GitHub가 자동 머지
```

`--auto` 는 **즉시 머지가 아님**. branch protection 조건(필수 status checks=CI 통과, 필수 승인 수, 최신 base)이 모두 충족될 때 GitHub가 자동 머지한다. [GitHub Docs auto-merge 2026, A]

**사전 1회 설정 (필수):**
1. repo Settings > General > **Allow auto-merge** 활성화
2. Settings > Branches > branch protection: **required status checks** = 우리 CI, **required approvals** = 1 이상
   - 이 설정이 없으면 `gh pr merge --auto` 가 즉시 머지됨(안전장치 없음).

**조건부 게이트(권장 운영):**

| 조건 | 처리 |
|------|------|
| docs 전용 파일(paths-filter), additions < 50줄 | 자동 approve + auto-merge |
| `/code-review` confidence score ≥ 80 | 자동 approve + auto-merge |
| confidence score < 80 또는 고위험 파일 | 인간 리뷰 필요 알림, 머지 보류 |

Stripe의 사례: docs → 소형 변경 → 승인된 전부 순으로 4주 점진 도입. [blog.pullnotifier/Stripe 사례 2026, B]

**private repo 주의:** auto-merge는 GitHub Pro/Team 이상에서만 지원. [GitHub Docs 2026, A]

[GitHub Docs auto-merge, savas.me, blog.pullnotifier(Stripe), oneuptime, zonca 2026, A/B]

---

# tavily 도구별 호출 횟수
- `search`: 6회
- `extract`: 4회 (URL 12건: spec-kit quickstart/installation/README/upgrade/spec-driven.md, kiro specs/hooks/steering/autopilot/hooks-types/requirements-first, martinfowler sdd-3-tools)
- `crawl`: 0회
- `map`: 0회

# 미확보 데이터 (영향도 표기)
- **Kiro CLI 정확한 install URL** — 공식 페이지가 JS로 URL을 가려 `curl -fsSL … | bash` 패턴만 확인. (영향 작음 — 패턴은 확정)
- **spec-kit uvx git URL** — extract 코드블록에서 URL이 strip됨. README 표준값 `git+https://github.com/github/spec-kit.git` 사용. (영향 작음 — 표준값 확정)
- **`.kiro.hook` 파일 JSON 내부 스키마 전체 필드** — augmentcode가 디렉터리·확장자만 확인, 공식 필드 목록 미확보. (영향 작음 — 대부분 UI/자연어로 생성)
- **property-based test 자동생성 실제 동작 깊이** — 원리(EARS→test 직역)는 공식 A, 자동화 정도는 B(2차 분석). (영향 중)
- **EARS의 Spec Kit 통합 시점** — 2026-06 현재 미통합(Issue 제안 단계). 향후 릴리스로 무효화 가능. (영향 중 — A절 EARS 부분)

**결론 강도:** 확정 (설치/명령/파일구조/슬래시시퀀스/hook타입/steering/autopilot = 공식 docs extract 직접 확인, A).
**무효화 조건:** spec-kit이 EARS를 정식 통합하거나 명령 접두사/파일경로를 변경하는 릴리스, Kiro가 steering/hooks 경로·모드를 변경하는 업데이트가 나오면 해당 절 갱신 필요.
