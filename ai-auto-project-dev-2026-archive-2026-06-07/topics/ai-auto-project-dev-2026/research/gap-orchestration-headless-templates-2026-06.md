# 충분성 감사: 오케스트레이션·헤드리스·레퍼런스 자료 (명세→배포 무인 자동화) (2026-06)

> **목적:** Matsen Spec Kit 워크스루 + Google Codelabs end-to-end를 결합해 **명세→설계→구현→테스트→배포까지 최소 사람개입으로 자동화**하는 환경을 만들 수 있는가? 그 오케스트레이션·헤드리스·레퍼런스 자료가 충분한가에 대한 **빈틈(gap) 감사**.
> **조사일:** 2026-06-07 | **결론 강도:** 잠정(확정 근접) — 핵심 메커니즘은 공식 1차 docs extract로 확인, 오케스트레이터/템플릿 사례는 2차(B).
> **신뢰도 표기:** A(1차/공식) / B(2차/업계분석) / C(단일/커뮤니티). 인용마다 `[발행일]` 부착. 2026 미만 소스는 폐기(예외: 배경용 2025 명시).
> **중복 회피:** 헤드리스 CLI 일반(`claude -p`/`codex exec`), CI Actions, worktree 병렬, 3중 검증게이트, hooks는 기존 조사(`howto-automation-glue-ci-parallel`, `02-구현-플레이북`)에 상세히 있음 → 본 문서는 **빈틈만**(슬래시명령 헤드리스화, 오케스트레이션 척추, 템플릿 repo, Codelabs↔SpecKit 접합, Agent SDK 무인 예제) 다룬다.

---

## 0. 두 필독 자료 정독 요약 — "어디까지 자동화되나"

### Matsen Spec Kit 워크스루 [matsen.fhcrc.org, 2026-02-10, A]
- 흐름: `constitution`(원칙 5개) → `/speckit.specify` → `/speckit.plan` → `/speckit.tasks` → `/speckit.analyze`(읽기전용 일관성 게이트) → `/speckit.implement`.
- implement 단계 = *"the agent executes the implementation… writes all the code and tests."* — **코드 + 테스트까지** 작성.
- **배포(deploy) 단계 없음.** CI/CD·릴리스·배포 언급 전무. 테스트 작성이 종착점.
- 형태: 사람이 에이전트와 **대화형 IDE 세션**으로 단계 진행(헤드리스 아님). 자동화의 본질은 "스펙으로 가드레일을 미리 세우면 에이전트가 피드백 없이 실행"하는 수준.
- **결론: Matsen은 spec→test까지만 커버. deploy는 비어 있음.**

### Google Codelabs "AI Agent End to End" (StoryGen) [codelabs.developers.google.com/sdlc, 2026, A]
- StoryGen 앱을 **build→test→deploy(Cloud Run)** 까지. 도구 = **Gemini CLI**(`gemini --model=gemini-2.5-flash`).
- 배포 자동화 핵심(실제 본문 프롬프트): *"Create a CI/CD pipeline … Generate: 1) cloudbuild.yaml 2) GitHub Actions workflow 3) deployment scripts. Auto-trigger on push to main, build+push Docker images, run tests, deploy to Cloud Run, staging/prod, notifications, secret management, rollback."*
- 인프라 = Cloud Assist 아키텍처 다이어그램 → Terraform("answer key" 블루프린트, 워크숍선 직접 실행 X).
- **SDD(spec/plan/tasks 산출물) 개념은 없음.** Gemini CLI 자유 프롬프트로 파이프라인을 생성하는 방식.
- **결론: Codelabs는 deploy 단계를 명시적으로 다룸(Spec Kit이 비는 부분을 메움). 단 SDD 구조는 없음.**

> **상보 관계:** Matsen(spec→test, SDD구조O, deploy X) + Codelabs(build→test→deploy, SDD구조X, deploy O). 두 자료를 합치면 이론상 spec→deploy 전 구간을 덮지만, **자동 접합은 안 됨**(Q4 참조).

---

## 질문 1~5 판정

### Q1. 헤드리스 SDD — `/speckit.*` 슬래시명령을 비대화(CI/`claude -p`/SDK)로 무인 실행할 수 있나?
**판정: 가능 (A)**

- `/speckit.*`는 마법이 아니라 `.claude/commands/`(또는 `.github/prompts/` 등) 안의 **prompt 파일**일 뿐이다. spec-kit README 명시: *"In non-interactive sessions, such as CI or piped runs, `specify init` defaults to GitHub Copilot unless you pass `--integration`."* → init 자체가 비대화 지원. [github/spec-kit, 2026, A]
- **공식 Agent SDK docs**가 커스텀 슬래시명령의 프로그래밍 호출을 명시:
  `query({ prompt: "/refactor src/auth/login.ts", options: { maxTurns: 3 } })` — 커스텀 명령이 `slash_commands` 목록에 포함되고 SDK로 직접 호출된다. [code.claude.com/docs/en/agent-sdk/slash-commands, 2026, A]
- 실사례: `claude -p "/cip"`로 커스텀 슬래시명령을 헤드리스 실행(commit+push 자동화). [Mark Shust/LinkedIn, 2026, B]
- ∴ `claude -p "/speckit.specify <설명>"` 및 Agent SDK `query()`로 무인 실행 가능. **단, "speckit 헤드리스" 전용 공식 문서/예제는 없음** — 일반 커스텀-슬래시명령 헤드리스 메커니즘에서 도출한 결론.
- ⚠️ 에이전트별 차이: Cursor CLI는 슬래시명령 **인자를 drop**(Claude/Gemini CLI는 정상). [spec-kit Issue #1264, 2026, A]
- ⚠️ `/speckit.implement`가 한 번에 전부 실행하는 문제 → `/implement-interactive`(phase/task 단위, stateless+idempotent) 커스텀 명령으로 분할 제어하는 사례. [LinkedIn/Natraj, 2026, B]

### Q0. [2026-06-07 확장조사] 프론트 글루 — 아이디어→시장조사→PM명세(PRD) 자동화를 SDD 앞단에 붙일 수 있나?
**판정: 가능 (A/B 혼합) — Claude Code 내장 기능만으로 구현 가능**

> ⚠️ 원 조사는 "기획" 단계를 의도적으로 범위 외(out-of-scope)로 두었으나, **사용자 명시 요청에 따라 구현 가능성·방법에 초점을 두어 범위를 확장**함. 완전 위임 성숙도는 낮음(0~20% 추정)이나 통합 부품은 이미 존재함.

#### pm-researcher 서브에이전트 구성

- `.claude/agents/pm-researcher/AGENT.md` 에 `tools: [WebSearch, WebFetch, Read, Glob]` 지정 + 시스템프롬프트 "You are a senior PM — conduct market research and produce a PRD" 패턴으로 즉시 구성 가능. [VoltAgent/awesome-claude-code-subagents, 21k★, 2026, B]
- WebSearch/WebFetch는 **외부 API 없이($0)** 경쟁사 크롤·시장 인텔리전스 수집 가능(실운영 사례: Adspirer, Duotach). [2026, B]
- MCP 강화: `.mcp.json`에 Tavily/Perplexity/Firecrawl 등록 → 서브에이전트 스코프별로 검색 품질 향상. [code.claude.com/docs/en/agent-sdk, 2026, A]
- 병렬 리서치: "경쟁사 3개에 대해 리서치 에이전트 3개를 동시에 생성해 가격·기능 표 작성" 단일 지시로 Claude Code가 병렬 서브에이전트 오케스트레이션. [timdietrich, 2026, B]
- Anthropic 공식 사전정의 에이전트 팩에 "market researcher" 포함(Claude Finance 플러그인). [mindstudio, 2026, B]

#### /market-spec 커스텀 슬래시명령

```markdown
<!-- .claude/commands/market-spec.md -->
# /market-spec
$ARGUMENTS 에 제품 아이디어를 전달하면 다음을 수행한다:
1. WebSearch + WebFetch 로 경쟁사·시장 규모·가격 조사 (병렬 서브에이전트 3개)
2. TAM/SAM/SOM 추정 (startup-business-analyst:market-sizing-analysis 스킬 활용)
3. PRD 초안을 input/spec-draft.md 에 저장
4. 완료 후 /speckit.specify 체이닝 가능 여부를 사용자에게 알림
```
[code.claude.com/docs/en/agent-sdk/slash-commands, 2026, A] [producttalk /competitive-research 구현 참조, 2026, B]

#### 헤드리스 체이닝 패턴 (0단계 추가)

```bash
# 0단계: 시장조사 → PRD 생성
claude -p "/market-spec 아이디어 한 줄" \
  --output-format text > input/spec-draft.md

# 1단계: PRD → SDD 명세 (기존 Q1 메커니즘)
claude -p "/speckit.specify $(cat input/spec-draft.md)"
```
[Q1 헤드리스 메커니즘(A) 결합, 2026-06-07 확장조사]

#### 이미 사용 가능한 스킬

| 스킬 | 용도 | 신뢰도 |
|------|------|--------|
| `startup-business-analyst:market-opportunity` | 시장 기회 분석 | B |
| `startup-business-analyst:market-sizing-analysis` | TAM/SAM/SOM | B |
| `startup-business-analyst:competitive-landscape` | 경쟁사 분석 | B |
| `startup-business-analyst:business-case` | 비즈니스 케이스 | B |
| `deep-research` | 멀티소스 팩트체크 리서치 | B |
| `brainstorming` | 아이디어 정제 | B |
| `content-research-writer` | 리서치→문서 작성 | B |

[현재 시스템 스킬 목록, 2026-06-07 확인, A]

**단서:** 산출물 품질은 입력 명확도와 검증 프로세스에 의존. 완전 무인 위임보다는 "에이전트 초안 → 사람 검토" 모델 권장. [2026-06-07 확장조사, B]

---

### Q2. 오케스트레이션 척추 — spec→plan→tasks→implement→test→**deploy**를 한 파이프라인으로 잇는 실제 예제/스크립트/패턴이 있나?
**판정: 부분가능 (B)**

- **단일 SDD 도구로 deploy까지 잇는 공식 파이프라인은 없다**(Spec Kit은 implement에서 멈춤, Matsen 확인).
- 그러나 deploy까지 포함한 **풀 SDLC 오케스트레이터 예제 다수** 존재:
  - **build-product.md 오케스트레이터**: `~/.claude/commands/build-product.md` = autonomous orchestrator. 단계 discovery→spec&UX→arch→implement→test→review→merge→**deploy**, `devops.md` 서브에이전트가 CI/CD·deployment 담당, 체크포인트에서만 사람 승인. [LinkedIn "From Idea to Production", 2026, B]
  - **vakaobr 워크플로**: `.claude/`에 `/discover /research /design-system /plan /implement /review /security /deploy-plan /observe /retro`. `/hotfix`=Research→Fix→Review→Deploy, `/sdlc/continue`=세션 재개. repo: `github.com/vakaobr/claude-code-ai-development-workflow`. [dev.to/anderson_leite, 2026, B]
  - **10-phase SDD orchestrator**: init→explore→propose→spec+design(병렬)→tasks→apply→review→verify→clean→archive, orchestrator는 코드 직접 안 씀, `quality-timeline.jsonl` 감사추적. [anthropics/claude-code Issue #32627, 2026, B]
  - **Ralph loop**(자율 CI/CD 실패수정 루프): `anthropics/claude-code/plugins/ralph-wiggum`, `tzachbon/smart-ralph`, `ClaytonFarr/ralph-playbook`, `alfredolopez80/multi-agent-ralph-loop`. [pasqualepillitteri, 2026, B]
- ∴ "spec→deploy 한 파이프라인" 패턴/스크립트는 존재하나, **Spec Kit 산출물을 그대로 받는 표준 deploy 단계는 없음** → 글루 필요(Q4).

### Q3. 레퍼런스 템플릿 repo — SDD + 에이전트 + CI/CD를 합친 보일러플레이트/스타터 repo가 GitHub에 있나?
**판정: 가능(다수 존재) (B) — 단 "SDD+에이전트+CI/CD 완비" 단일 repo는 부분적**

실제 GitHub repo (전부 2026 활성):
| repo | 포함 내용 | 등급 |
|------|----------|------|
| `github.com/vakaobr/claude-code-ai-development-workflow` | 풀 SDLC `.claude/` 명령(discover→deploy-plan→observe→retro), 단계별 markdown 아티팩트 | B |
| `github.com/maikhir/spec-driven-workflow` | Spec→Design→Impl→Coding Steps + Architecture/Security/Test Reviews 멀티에이전트 | B |
| `github.com/vitorbritto/braddock` | governed workflow + traceable artifacts + disciplined execution | B |
| `github.com/SufficientDaikon/sdd-copilot-agents` | 4-agent SDD(spec-writer/implementer/reviewer/packager) for Copilot CLI | B |
| `github.com/greynewell/agentic-template` | AGENTS.md/CLAUDE.md/CHANGELOG/README 스캐폴드 스타터(컨텍스트 기반) | B |
| `github.com/topics/spec-driven-development` | 위 + spec-forge, Plans, map-spec, agentspec 등 카탈로그 | A(목록) |

- ⚠️ **주의:** 대부분 spec→implement→review 중심. **deploy/CI-CD까지 1차 검증된 "production-ready 완비" 단일 보일러플레이트는 없음.** vakaobr의 `/deploy-plan`은 "배포 *계획*" 아티팩트이지 실배포 자동화 깊이는 미확인(스니펫/README 기반, 실코드 extract 미실시). braddock도 거버넌스 중심. "완비" 주장은 과장 주의.

### Q4. Codelabs↔SpecKit 결합 — 접합부(spec 산출물→Codelabs 배포단계)가 자연스럽게 이어지나, 수작업 글루가 필요한가?
**판정: 수작업 글루 필요 (B)**

- Spec Kit 산출물 = `specs/<branch>/{spec,plan,tasks,data-model,contracts}` + implement에서 코드+테스트.
- Codelabs deploy = Gemini CLI에 **자유 프롬프트**로 `cloudbuild.yaml`/GitHub Actions/Cloud Run 생성. **SDD 산출물을 입력으로 받는 구조가 아님.**
- 자동 접합 경로 없음. 접합 방법: implement 완료 후 → "이 repo를 Cloud Run에 배포하는 cloudbuild.yaml+GitHub Actions 생성(rollback·secret 포함)" 프롬프트를 **별도 단계로 추가**. 이를 커스텀 `/deploy` 슬래시명령(`.claude/commands/deploy.md`)으로 박으면 한 흐름으로 보이게 만들 수 있으나, **그 글루 단계는 사용자가 직접 설계**해야 한다. 표준화된 어댑터는 없음.

### Q4-B. [2026-06-07 확장조사] 백 글루 — PR 리뷰 자동화 + 조건부 auto-merge를 파이프라인에 붙일 수 있나?
**판정: 가능 (A/B 혼합) — 리뷰=Claude Code 공식, 머지=gh/GitHub 분담**

> ⚠️ 원 조사의 #1 안티패턴은 "리뷰 없는 PR 머지"였음. 본 확장은 **리뷰 자동화를 전제로 조건부 머지**를 추가하는 방향으로 안티패턴을 해소하며 범위를 확장함.

#### 리뷰 자동화 경로 (4가지)

| 경로 | 방법 | 신뢰도 |
|------|------|--------|
| (1) `/code-review` 플러그인 | Anthropic 공식 내장, 다수 서브에이전트 병렬 감사 + confidence scoring(기본 임계값 80), `--comment`로 gh CLI 인라인 코멘트 게시. `commands/code-review.md`에서 임계값/관점 조정 가능. | A |
| (2) `claude-code-action@v1` | GitHub Actions `on: pull_request types:[opened,synchronize]` → 자동 리뷰 코멘트. | A |
| (3) Code Review 제품 | claude.ai admin 활성화, PR 열림/푸시마다 Anthropic 인프라 멀티에이전트 + verification 단계, `@claude review` 수동 트리거. | A |
| (4) 헤드리스 한 줄 | `gh pr diff $PR \| claude -p --max-turns 3 --max-budget-usd 1.50 "리뷰"` | B |

[anthropics/claude-code 레포 code-review 플러그인 README, code.claude.com/docs/en/code-review, 2026, A] [Trigger.dev, 2026, B]

#### 머지 자동화 — gh + GitHub auto-merge 분담

```bash
# 리뷰 코멘트 게시 후 승인 + auto-merge 활성화
gh pr review --approve "$PR_URL"
gh pr merge --auto --squash "$PR_URL"
```

- `--auto` = 즉시머지 아님. branch protection 조건(필수 status checks=CI 통과 + 필수 승인 수 + 최신 base) 충족 시 **GitHub가 자동 머지**. [GitHub Docs auto-merge, 2026, A]
- 사전 1회 설정: repo Settings > General > Allow auto-merge 켜기 + Settings > Branches branch protection(required status checks=CI, required approvals=1). 없으면 즉시 머지됨(안전장치 무효). [GitHub Docs, 2026, A]
- 에이전트가 PR 생성과 동시에 auto-merge 활성화: `gh pr create` 시 reviewer 추가 + auto-merge on → CI 통과하면 머지(수동 머지 단계 없음). 에이전트에 별도 GitHub App 아이덴티티 부여 권장. [savas.me, 2026, B]

#### 조건부/confidence 게이트 패턴

```yaml
# GitHub Actions: 저위험 PR만 자동 승인·머지
- uses: dorny/paths-filter@v2
  id: filter
  with:
    docs: 'docs/**'
- if: steps.filter.outputs.docs == 'true'
  run: |
    gh pr review --approve "$PR_URL"
    gh pr merge --auto --squash "$PR_URL"
```

- 저위험 기준 예시: docs 전용 paths-filter, additions < 50줄, `/code-review` confidence score ≥ 임계값.
- 고위험(코어 로직·보안)은 사람 리뷰 유지. Stripe 4주 점진 사례(docs→소형→승인 전부). [blog.pullnotifier/Stripe, oneuptime, 2026, B]
- ⚠️ **private repo auto-merge는 GitHub Pro/Team 이상 필요.** branch protection 없으면 안전장치 없이 즉시 머지됨 — 반드시 사전 설정 확인. [GitHub Docs, 2026, A]

#### 확장 파이프라인 전체 흐름 [2026-06-07 확장조사]

```
[아이디어 한 줄]
  → ① /market-spec  (시장조사·검증·PRD: pm-researcher 서브에이전트 + WebSearch + Tavily MCP)
  → ② /speckit.*   (SDD: specify→plan→tasks→implement)
  → ③ hook(Stop exit2) + CI  (false-green 차단, 기존 조사)
  → ④ /code-review 자동리뷰 (confidence score 게이트)
       → 저위험: gh pr review --approve + gh pr merge --auto
       → 고위험: 사람 리뷰 대기
  → (배포는 Q4 글루: 커스텀 /deploy 슬래시명령)
```

---

### Q5. Agent SDK 기반 무인 오케스트레이션 — 전체 SDLC를 스크립트로 돌리는 공개 예제가 있나?
**판정: 부분가능 (B)**

- 공식 Agent SDK docs: *"CI/CD pipelines → SDK", "Production automation → SDK"*. `query()` 루프가 자율 실행, 20+ 빌트인 툴(Read/Write/Edit/Bash/WebFetch/Agent 등). [code.claude.com/docs/en/agent-sdk/overview, 2026, A]
- 부품은 다 있으나 **미제공**(직접 구현 필요): built-in retry, durable execution/crash recovery, default turn/budget limit, multi-tenant 배포, 중앙 guardrail, observability 대시보드. [augmentcode, 2026, B]
- 배포: Modal `@modal.web_endpoint`로 에이전트를 HTTP 엔드포인트화(최대 24h), Trigger.dev v3는 1h 상한. [mindstudio, 2026, B]
- 세션 체이닝 셸 루프(완전 자율): `while true; do claude --dangerously-skip-permissions … done`. [augmentcode, 2026, B]
- Anthropic 워크숍(Thariq Shihipar): Harness를 처음부터 구축(Agent Loop, Bash tool, context engineering). [YouTube, 2026, B/배경]
- ∴ **"명세→배포 전 구간을 한 SDK 스크립트로 무인 실행"하는 단일 완성 공개 예제는 없음.** 자율 루프·배포·세션 체이닝 부품은 전부 존재하나, **조립은 사용자 몫.**

---

## 충분성 소결론 — 이 빈틈이 메워졌나?

**부분적으로 메워짐 — "메커니즘·부품은 충분, 완성 레퍼런스는 불충분".**

0. **[2026-06-07 확장조사] 프론트 글루(Q0): 가능(A/B).** pm-researcher 서브에이전트 + WebSearch + `/market-spec` 커스텀명령으로 시장조사→PRD 자동화 부품이 Claude Code 내에 이미 존재. 완전 위임 성숙도는 낮으나 조립 가능.
1. **헤드리스 SDD(Q1): 메워짐(A).** `/speckit.*`를 `claude -p`/Agent SDK로 무인 실행하는 메커니즘은 공식 docs로 확정. 다만 speckit 전용 헤드리스 예제는 없어 사용자가 직접 엮어야 함.
2. **오케스트레이션 척추(Q2)·템플릿(Q3): 부분 메워짐(B).** spec→deploy를 잇는 오케스트레이터/템플릿 repo는 여럿 있으나, **Spec Kit 산출물을 받아 deploy까지 1차 검증된 완비 보일러플레이트는 부재.** deploy 단계 깊이는 대부분 "계획"에 머묾.
3. **Codelabs↔SpecKit 접합(Q4): 안 메워짐 — 수작업 글루 필수.** 두 자료는 상보적이나 자동 어댑터가 없어, implement→deploy 사이를 커스텀 `/deploy` 글루로 사용자가 직접 설계해야 함.
3-B. **[2026-06-07 확장조사] PR 리뷰·머지 글루(Q4-B): 가능(A/B).** 공식 `/code-review` + `gh pr merge --auto` 조합으로 조건부 자동 머지 구현 가능. branch protection 사전 설정 필수.
4. **Agent SDK 무인 전체 SDLC(Q5): 부분 메워짐(B).** 부품 완비, 완성 공개 예제 부재.

**핵심 진실(기존 `aapd-end-to-end-example-urls` 메모와 일치):** "완전 무인 spec→deploy 재현 가능 단일 공개 예제·완비 보일러플레이트"는 2026-06 현재 **사실상 없다.** 단 **[2026-06-07 확장조사] 프론트(시장조사→PRD)·리뷰·머지 자동화 부품은 Claude Code 내부에 이미 존재함** — 공식 `/code-review` 플러그인, `gh pr merge --auto`, pm-researcher 서브에이전트+WebSearch가 각각 독립적으로 동작하므로, 완성 레퍼런스가 없더라도 사용자가 직접 조립하면 아이디어→머지 전 구간을 무인화할 수 있다. 따라서 명세→배포 무인 환경은 다음을 사용자가 **직접 조립**해야 한다:
- (a) **[2026-06-07 확장조사] 프론트 글루**: pm-researcher 서브에이전트 + WebSearch/MCP + `/market-spec` → `input/spec-draft.md` → `/speckit.specify` 체이닝 — Q0
- (b) 헤드리스 슬래시명령(`claude -p "/speckit.*"`) — Q1
- (c) Spec Kit이 비는 **deploy 글루 단계**(Codelabs식 cloudbuild/Actions/Cloud Run 프롬프트를 커스텀 `/deploy`로) — Q4
- (d) **3중 검증게이트**(hook+CI+사람리뷰, false-green 차단) — 기존 조사
- (e) **[2026-06-07 확장조사] 백 글루**: `/code-review` 자동리뷰(confidence 게이트) + 조건부 `gh pr review --approve` & `gh pr merge --auto` — Q4-B
- (f) 장기/무인 유지는 Ralph loop·세션 체이닝 — Q2/Q5

즉, **이 두 자료(Matsen+Codelabs)만으로는 불충분**하다. 결합 시 spec→test(Matsen) + deploy(Codelabs)로 구간은 덮이지만 **접합 글루와 검증게이트는 별도 조사·설계 필요**하며, 그 부분은 기존 사내 조사(`02-구현-플레이북`, `howto-automation-glue-ci-parallel`)가 보완한다.

---

## 확보하지 못한 것 (영향도)
- vakaobr/braddock 등 repo의 **deploy 단계 실제 코드 깊이** — README/스니펫 기반, 실파일 extract 미실시 (영향 중: Q3 "완비" 판정의 정밀도).
- **speckit 헤드리스 전용 공식 문서** — 존재하지 않음. 메커니즘으로 도출 (영향 작음: 메커니즘은 A로 확정).
- **Codelabs 전체 단계 본문** — 단일페이지 codelab이라 map은 언어변형만 반환, 일부 섹션만 extract (영향 작음: deploy 단계 핵심 프롬프트는 확보).
- "spec→deploy 무인 단일 공개 예제" — 부재 자체가 결론(영향 큼: 충분성 소결론의 근거).

## tavily 도구별 호출 수
`search: 7 / extract: 4(URL 5건) / crawl: 0 / map: 1` (모든 search `start_date=2026-01-01`)
- search: spec-kit boilerplate / speckit headless CI / Agent SDK full SDLC / SDD template deploy repo / claude -p slash command headless (+기존 사내 조사 Read 3건은 별도)
- extract: matsen walkthrough, codelabs/sdlc/instructions, dev.to(vakaobr SDLC)+augmentcode(Agent SDK)
- map: codelabs.developers.google.com/sdlc (단일페이지 확인)

## 무효화 조건
- Spec Kit이 `/speckit.deploy` 또는 헤드리스 전용 모드를 정식 출시하면 Q1/Q2 갱신.
- GitHub/Anthropic이 SDD+CI/CD 완비 공식 스타터를 내면 Q3/충분성 결론 갱신.
- Agent SDK가 durable execution/완성 SDLC 예제를 공식 제공하면 Q5 갱신.
