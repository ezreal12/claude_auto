# RAW 백업: AAPD 오케스트레이션·헤드리스·템플릿 충분성 감사 (2026-06-07)

조사 목적: Matsen Spec Kit 워크스루 + Google Codelabs end-to-end 결합으로 명세→배포 무인 자동화 환경 구축 가능성 + 오케스트레이션/헤드리스/레퍼런스 충분성.
tavily: search 7 / extract 4 / crawl 0 / map 1. 모든 search start_date=2026-01-01.

## 정독 1: Matsen Spec Kit 워크스루 (extract)
URL: https://matsen.fhcrc.org/general/2026/02/10/spec-kit-walkthrough.html [2026-02-10, A]
- constitution 원칙 5개(Prototype-First, Fail Fast, Snakemake Best Practices, Real Tests Real Data, Clean Code) 정의.
- 흐름: constitution → /speckit.specify → /speckit.plan → /speckit.tasks → /speckit.analyze(읽기전용 일관성 게이트) → /speckit.implement.
- implement = "the agent executes the implementation… writes all the code and tests."
- **배포(deploy) 단계 없음.** 테스트까지만(코드+테스트 작성). CI/CD/배포 언급 없음.
- 형태: 사람이 에이전트와 대화하며 단계 진행하는 단일 IDE 워크스루(헤드리스 아님). 자동화는 "스펙 잡으면 에이전트가 피드백 없이 실행" 수준.

## 정독 2: Google Codelabs "AI Agent End to End" (extract)
URL: https://codelabs.developers.google.com/sdlc/instructions [2026, A]
- StoryGen 앱을 build→test→deploy까지. Gemini CLI(gemini --model=gemini-2.5-flash) 사용.
- 배포 자동화 핵심 프롬프트(실제 본문): "Create a CI/CD pipeline for my StoryGen app using Google Cloud Build and GitHub integration. Generate: 1) cloudbuild.yaml(backend) 2) GitHub Actions workflow 3) deployment scripts. Requirements: auto-trigger on push to main, build+push Docker images, run automated tests, deploy to Cloud Run, staging/prod, notifications, secret management, rollback."
- Cloud Assist 아키텍처 다이어그램 → Terraform("answer key" 블루프린트, 워크숍선 직접 실행 안 함).
- 디렉터리 단계: ~/storygen-learning/05a_CICD_Pipeline_Ready 등 단계별 폴더.
- **즉, Codelabs는 deploy 단계를 명시적으로 다룸(Spec Kit이 비는 부분).** 단 SDD(spec/plan/tasks 산출물) 개념은 없음 — Gemini CLI 자유 프롬프트로 파이프라인 생성.

## Q1 헤드리스 SDD — 가능 (A)
- spec-kit README: "In non-interactive sessions, such as CI or piped runs, `specify init` defaults to GitHub Copilot unless you pass `--integration`." → init은 비대화 지원 명시. [github/spec-kit, A]
- /speckit.* 슬래시명령 = .claude/commands/ (또는 .github/prompts 등)의 prompt 파일일 뿐.
- 공식 Agent SDK docs(code.claude.com/docs/en/agent-sdk/slash-commands): query({prompt:"/refactor src/auth/login.ts", options:{maxTurns:3}}) — 커스텀 슬래시명령을 SDK에서 프로그래밍 호출. slash_commands 목록에 커스텀 포함. [A]
- Mark Shust(LinkedIn): `claude -p "/cip"` 로 커스텀 슬래시명령 헤드리스 실행 확인. alias cip="claude -p /cip --permission-mode acceptEdits". [B]
- ∴ `claude -p "/speckit.specify ..."` 및 Agent SDK query()로 무인 실행 가능. 단 공식적으로 "speckit 헤드리스" 전용 문서/예제는 없음 — 메커니즘(커스텀 슬래시명령 헤드리스)으로 도출.
- 주의: Issue #1264 — Cursor CLI는 슬래시명령 인자를 drop(Claude/Gemini는 정상). 에이전트별 차이 존재. [A]
- implement 한 번에 다 하는 문제 → /implement-interactive 커스텀(phase/task 단위, stateless+idempotent) 사례. [LinkedIn, B]

## Q2 오케스트레이션 척추 (spec→…→deploy 한 파이프라인) — 부분가능 (B)
- 단일 SDD 도구로 deploy까지 잇는 공식 파이프라인은 없음(Spec Kit은 implement에서 멈춤).
- 그러나 풀 SDLC 오케스트레이터 예제 다수:
  - LinkedIn "From Idea to Production: Full-SDLC Multi-Agent Claude Code": ~/.claude/commands/build-product.md = autonomous orchestrator. 단계: discovery→spec&UX→arch→implement→test→review→merge→deploy. devops.md 서브에이전트가 CI/CD·deployment. 체크포인트에서만 사람 승인. [B]
  - dev.to anderson_leite: .claude/ 디렉터리에 /discover /research /design-system /plan /implement /review /security /deploy-plan /observe /retro. repo: github.com/vakaobr/claude-code-ai-development-workflow. /hotfix=Research→Fix→Review→Deploy, /sdlc/continue=세션재개. [B]
  - anthropics/claude-code issue#32627: 10-phase SDD(init→explore→propose→spec+design→tasks→apply→review→verify→clean→archive), orchestrator가 코드 직접 안 씀, quality-timeline.jsonl 감사추적. [B]
- Ralph loop = 자율 CI/CD 실패수정 루프. repos: anthropics/claude-code/plugins/ralph-wiggum, tzachbon/smart-ralph, ClaytonFarr/ralph-playbook, alfredolopez80/multi-agent-ralph-loop. [pasqualepillitteri, B]
- ∴ "spec→deploy 한 파이프라인" 패턴/스크립트는 존재하나, Spec Kit 산출물을 그대로 받는 표준 deploy 단계는 없음 → 글루 필요(아래 Q4).

## Q3 레퍼런스 템플릿/보일러플레이트 repo — 가능 (B), 단 "SDD+에이전트+CI/CD 완비" 단일 repo는 부분적
실제 GitHub repo:
- github.com/vakaobr/claude-code-ai-development-workflow — 풀 SDLC .claude/ 명령(deploy-plan 포함). [B]
- github.com/greynewell/agentic-template — AGENTS.md/CLAUDE.md/CHANGELOG/README 스캐폴드 스타터. [B]
- github.com/maikhir/spec-driven-workflow — Spec→Design→Impl→Coding Steps + Architecture/Security/Test Reviews 멀티에이전트. [B]
- github.com/vitorbritto/braddock — governed workflow, traceable artifacts. [B]
- github.com/SufficientDaikon/sdd-copilot-agents — 4-agent SDD(spec-writer/implementer/reviewer/packager) for Copilot CLI. [B]
- GitHub Topics: github.com/topics/spec-driven-development (braddock, spec-forge, Plans, map-spec 등). [A 목록]
- 주의: 대부분 spec→implement→review 중심. deploy/CI-CD까지 1차로 검증·완비된 단일 보일러플레이트는 vakaobr(deploy-plan은 "계획"이지 실배포 자동화 깊이는 미확인)·braddock 정도. "production-ready 완비"는 과장 주의.

## Q4 Codelabs↔SpecKit 접합 — 수작업 글루 필요 (B)
- Spec Kit 산출물 = specs/<branch>/{spec,plan,tasks,data-model,contracts}. implement에서 코드+테스트까지.
- Codelabs deploy 단계 = Gemini CLI에 자유 프롬프트로 cloudbuild.yaml/GitHub Actions/Cloud Run 생성. SDD 산출물을 입력으로 받는 구조 아님.
- 자연스러운 자동 접합 없음. 접합 방법: implement 완료 후 → "이 repo를 Cloud Run에 배포하는 cloudbuild.yaml+GitHub Actions 생성" 프롬프트를 별도 단계로 추가(=커스텀 /deploy 슬래시명령으로 박으면 한 흐름). 즉 사람이 글루 단계를 직접 설계해야 함.

## Q5 Agent SDK 무인 전체 SDLC 공개 예제 — 부분가능 (B)
- 공식 Agent SDK docs: "CI/CD pipelines → SDK", "Production automation → SDK". query() 루프가 자율 실행. 20+ 빌트인 툴(Read/Write/Edit/Bash/WebFetch/Agent 등). [A]
- 미제공(augmentcode 표): built-in retry, durable execution/crash recovery, default turn/budget limits, multi-tenant, 중앙 guardrail, observability 대시보드 → 직접 구현 필요. [B]
- Modal/Trigger.dev에 Agent SDK 에이전트 배포(@modal.web_endpoint, 최대 24h). [mindstudio, B]
- 세션 체이닝 셸 루프: while true; do claude --dangerously-skip-permissions … done (augmentcode). [B]
- Workshop 영상(Thariq Shihipar/Anthropic): Harness 직접 구축(Agent Loop, Bash tool, context engineering). [YouTube, B/배경]
- ∴ "스펙→배포 전체를 한 SDK 스크립트로 무인" 단일 완성 공개 예제는 없음. 부품(자율루프·배포·세션체이닝)은 다 있으나 조립은 사용자 몫.

## 충분성 소결론
- Matsen = spec→test(코드+테스트)까지, **deploy 없음**, 대화형.
- Codelabs = build→test→**deploy(Cloud Run)** 다루나 **SDD 산출물 개념 없음**.
- 두 자료는 상보적이나 자동 접합 안 됨 → 명세→배포 무인화는 (a)헤드리스 슬래시명령 + (b)커스텀 /deploy 글루 단계 + (c)3중 검증게이트(기존 조사)로 사용자가 직접 조립해야 함.
- 빈틈 메워짐: 헤드리스 SDD 메커니즘(A), 풀SDLC 오케스트레이터/템플릿 repo(B), Agent SDK 부품(B) 모두 확인.
- 미해결: "완전 무인 spec→deploy 재현 가능 단일 공개 예제·완비 보일러플레이트" 부재(기존 end-to-end-example-urls 메모와 일치).

## [2026-06-07 확장조사] 프론트·백 글루 추가
- **프론트 글루(Q0):** pm-researcher 서브에이전트(.claude/agents/) + WebSearch/WebFetch + Tavily MCP → `/market-spec` 커스텀명령으로 시장조사→PRD(input/spec-draft.md) 자동 생성 후 `/speckit.specify` 헤드리스 체이닝 가능. startup-business-analyst·deep-research 등 기존 스킬 활용. 성숙도는 낮으나(완전 위임 0~20%) 부품은 존재(A/B). [VoltAgent, mindstudio, producttalk, 2026]
- **백 글루(Q4-B):** 공식 `/code-review` 플러그인(confidence 게이트 80) + `gh pr review --approve` + `gh pr merge --auto --squash` 조합으로 조건부 자동 머지 구현 가능. branch protection(required status checks + approvals) 사전 설정 필수, 없으면 즉시 머지(안전장치 무효). 저위험(docs/소형 PR)만 자동, 고위험은 사람 대기 권장(Stripe 점진 사례). [GitHub Docs auto-merge(A), anthropics/claude-code code-review(A), savas.me(B), 2026]
- **결론 갱신:** "완성 무인 spec→deploy 단일 공개 예제 없음"은 유지. 단 프론트(시장조사·PRD)·리뷰·머지 자동화 부품은 Claude Code 내부에 이미 존재 → 사용자가 직접 조립하면 아이디어→머지 전 구간 무인화 가능.

## 미확보
- vakaobr/braddock 등 repo의 deploy 단계 실제 코드 깊이(extract 미실시, 스니펫/README 기반).
- speckit 헤드리스 전용 공식 문서(없음 — 메커니즘 도출).
- Codelabs 전체 단계 본문(단일페이지 codelab, 일부 extract만).
