# aapd howto Spec Kit + Kiro raw 백업 (2026-06-07)

상위 프로젝트: ai-auto-project-dev-2026
상세 리포트: topics/ai-auto-project-dev-2026/research/howto-spec-kit-kiro-sdd-2026-06.md

## tavily 호출 (모두 start_date=2026-01-01)
- search 6 / extract 4(URL 12건) / crawl 0 / map 0
1. search "Spec Kit installation specify init uvx slash commands ..."
2. search "AWS Kiro spec mode requirements design tasks hooks steering autopilot supervised 2026"
3. search "Kiro requirements.md EARS WHEN THE SYSTEM SHALL ..."
4. search "Spec Kit spec.md EARS notation acceptance scenarios constitution.md article"
5. search "Spec Kit vs Kiro comparison when to use 2026"
6. extract: spec-kit quickstart.html + installation.html
7. extract: kiro.dev/docs/specs + hooks + steering
8. extract: github.com/github/spec-kit README + upgrade.html
9. extract: kiro.dev autopilot + hooks/types + specs/concepts
10. extract: spec-kit spec-driven.md + kiro requirements-first
11. extract: martinfowler.com sdd-3-tools.html

## 핵심 사실 + 출처 + 발행일

### Spec Kit (github.github.com/spec-kit 공식 docs, A)
- 설치(일회): `uvx --from git+https://github.com/github/spec-kit.git specify init <PROJECT>` 또는 `... specify init .`(현재 폴더) [quickstart, A]
- 설치(영구): `uv tool install specify-cli --from git+https://github.com/github/spec-kit.git` 후 `specify init <P> --integration copilot`. pipx도 가능 `pipx install git+...` [installation, A]
- 옵션: `--integration <agent>`(claude/copilot/gemini/cursor/codex/qwen/opencode 등 30+), `--script sh|ps`, `--ignore-agent-tools`, `--here`, `--force`, `--no-git`, `--integration-options="--skills"`(skills 모드) [installation/upgrade/README, A]
- 검증: `specify version`, `specify self check`(읽기전용), `specify integration list`, `specify check` [installation/README, A]
- 슬래시 명령 시퀀스: /speckit.constitution → /speckit.specify → (/speckit.clarify) → /speckit.plan → (/speckit.checklist) → /speckit.tasks → /speckit.analyze → /speckit.implement [quickstart+den.dev mermaid, A]
- Codex CLI skills 모드는 `$speckit-` 접두사 사용 [README, A]
- 파일구조: `.specify/memory/constitution.md`, `.specify/templates/`, `.specify/scripts/bash/`(or powershell/), 슬래시명령은 `.claude/commands/`(Claude) / `.github/prompts/`(Copilot) / `.pi/prompts/`(Pi) [upgrade+installation, A]
- specify 생성 spec 폴더: `specs/[branch-name]/` 안에 spec.md, plan.md, data-model.md, contracts/, research.md, tasks.md, quickstart.md (한 spec=여러 파일) [spec-driven.md + martinfowler, A]
- constitution = 9 articles (memory/constitution.md). Article I Library-First, Article IX Integration-First Testing(real DB>mocks, contract tests mandatory). 템플릿 phase gate가 complexity 정당화 강제(Complexity Tracking) [spec-driven.md, A]
- spec.md 끝에 checklist(content quality / requirement completeness / execution status)로 LLM 자기검토 [martinfowler, A]
- /speckit.plan은 constitution을 grounding으로 research/data contract/quickstart 생성 [MS dev blog, A]
- EARS는 spec-kit에 아직 기본 통합 아님(Issue #1356 제안 단계). 5 패턴: Ubiquitous(The system shall), Event(When..., the system shall), State(While..., the system shall), Unwanted(If..., then the system shall), Optional(Where..., the system shall) [Issue#1356 + alistairmavin, A패턴/B통합상태]
- --no-git 시 SPECIFY_FEATURE env로 feature 디렉터리 수동 지정 [upgrade, A]

### Kiro (kiro.dev/docs 공식, A)
- 설치 CLI: `curl -fsSL <kiro install> | bash`(mac/linux/win). VS Code(Code OSS) 기반 IDE. [kiro.dev, A]
- spec 생성: Kiro pane `+` under Specs 또는 chat에서 Spec 선택 → Feature or Bug 선택 → Feature면 Requirements-First or Design-First workflow 선택 [specs docs, A]
- 3문서: requirements.md(EARS user story+acceptance), design.md(architecture+sequence diagram+data flow+error handling+testing strategy), tasks.md(discrete trackable, 실시간 status, 요구번호 1.1/1.2 매핑, 개별/일괄/병렬 실행) [specs + martinfowler, A]
- requirements.md 구조: # Requirements Document / ## Introduction / ### Requirement N: User Story "As a..., I want..., so that..." / ### Acceptance Criteria 1. WHEN [조건] THE SYSTEM SHALL [동작] [promptz.dev + requirements-first docs, A]
- 실제 예시(공식): "WHEN a user submits valid registration data THE SYSTEM SHALL create a new user account" [requirements-first docs, A]
- Quick Plan: 승인 게이트 없이 req+design+tasks 한번에 생성. Analyze Requirements: 불일치/모호/누락 검출. Bugfix Specs 별도. [specs docs, A]
- EARS→property-based test 추출: 테스트성=EARS 핵심 이점, 각 요구가 test case로 직역. martinfowler는 Kiro acceptance를 "GIVEN..WHEN..THEN" 형식으로도 관찰 [aws.plainenglish + martinfowler, A설명/B자동화정도]
- Autopilot(default): 자율 end-to-end, 승인없이 파일/명령/아키텍처결정. revert/interrupt 가능. Supervised: file edit 포함 turn마다 승인 yield, hunk 단위 accept/reject. chat 토글 전환. [autopilot docs, A]
- Steering: `.kiro/steering/`(workspace) 또는 `~/.kiro/steering/`(global). 기본3: product.md, tech.md, structure.md. front matter YAML `inclusion: always|fileMatch|manual`. AGENTS.md 지원(항상 포함, inclusion mode 미지원) [steering docs + martinfowler, A]
- Hooks: `.kiro/hooks/*.kiro.hook`. AI prompt 또는 shell command 실행. UI: Cmd/Ctrl+Shift+P → "Kiro: Open Kiro Hook UI" 또는 자연어로 생성. 타입: Prompt Submit(USER_PROMPT env), Agent Stop, Pre/Post Tool Use(Tool name 필터, @regex/@mcp.*sql.*), File Create/Save/Delete(glob), Pre/Post Task Execution(spec task status), Manual Trigger [hooks + hooks/types + augmentcode, A]
- Kiro agent layer는 Anthropic Claude 모델 한정(Bedrock). 무료 50 credits/월 + 신규 500 bonus [augmentcode + morphllm, B]

### 비교 (B, 업계분석)
- Spec Kit: agent-agnostic 오픈소스 CLI(MIT, ~75k stars), greenfield single-repo, 4단계, 1 agent at a time, 워크스페이스에 모든 산출물(가장 커스터마이즈 가능), 컴플라이언스 자체 없음 [augmentcode + martinfowler, B]
- Kiro: AWS 통합 IDE, EARS 구조, hooks 자동화, AWS-native/formal docs팀 적합, 작은 변경엔 EARS 오버헤드(Martin Fowler 지적), spec 자동동기화 안됨(수동 re-run) [augmentcode + martinfowler, B]
- 선택기준: 이식성/무비용/멀티에이전트 → Spec Kit. AWS 생태계+추적가능 요구문서+IDE 통합 → Kiro.

## 미확보 데이터
- Kiro hook 파일 JSON 내부 스키마 전체 필드(영향 작음, augmentcode가 .kiro.hook 확장만 확인)
- Kiro CLI 정확한 install URL(공식 페이지 JS로 URL strip, curl|bash 패턴만 확인, 영향 작음)
- spec-kit uvx URL이 extract에서 strip됨 → README 표준값 git+https://github.com/github/spec-kit.git 사용(영향 작음)
- property-based test 자동생성 실제 동작 깊이(영향 중, 설명은 A지만 자동화 정도는 B)

## [2026-06-07 확장조사] 파이프라인 앞뒤 확장
- **0단계 추가**: `/speckit.specify` 입력을 사람이 작성하는 대신, 시장조사 PM 서브에이전트(WebSearch/WebFetch/Tavily MCP + startup-business-analyst 스킬)가 PRD 초안(`input/spec-draft.md`)을 생성하고 헤드리스 체이닝으로 투입 가능. `.claude/commands/market-spec.md` 또는 `.claude/agents/market-researcher/AGENT.md`로 구현. Kiro requirements-first 시작점에도 동일 적용 가능. [code.claude.com/docs/en/agent-sdk/slash-commands, VoltAgent 2026, A/B]
- **후단 추가**: `/code-review --comment`(Anthropic 공식 플러그인, confidence score 게이트) → `gh pr review --approve` + `gh pr merge --auto --squash` (branch protection 조건 충족 시 GitHub 자동 머지). private repo는 GitHub Pro/Team 이상 필요. 저위험(docs/소형)만 자동, 고위험은 인간 리뷰 유지 권장. [code.claude.com/docs/en/code-review, GitHub Docs auto-merge 2026, A]
- 전체 흐름: `[아이디어] → /market-spec → /speckit.* SDD → hook+CI → /code-review → gh pr merge --auto → (배포)` [2026-06-07 확장조사, A/B]
