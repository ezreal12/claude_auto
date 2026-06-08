# 프론트스테이지 자동화 글루: 시장수요 조사·검증 → PM 명세 생성 구축 가이드 (2026-06)

> **독자**: SDD 파이프라인 앞단에 "기획·시장조사" 단계를 실제로 붙일 개발자
> **결론 강도**: 통합 가능(A) — Claude Code 내부 기능(서브에이전트+WebSearch/WebFetch+MCP+스킬)만으로 외부 도구 없이 구현 가능. 명령/도구셋은 공식 docs·repo·기존 스킬로 확인. 다만 산출물 *품질·성숙도*는 별도 문제(§4 단서 참조).
> **조사일**: 2026-06-07 | **tavily 호출**: search 6 / extract 1(4URL) / crawl 0 / map 0 (모든 search `start_date=2026-01-01`)
> **신뢰도 표기**: 각 인용에 `[발행일: 2026-MM]` + A(1차)/B(2차)/C(가설)
> **스코프 노트 [2026-06-07 확장조사]**: 원 조사는 "기획(시장조사·PM 명세)"을 **의도적으로 제외**했고(완전위임 성숙도 최하위 0~20%), 본 문서는 그 제외를 **계획적으로 되돌려** "기획 단계를 우리 파이프라인에 통합하는 방법"에 초점을 둔다. 성숙도·정확도 논쟁보다 **구현(통합 가능성)을 우선**한다는 사용자 결정에 따른다.

전체 그림: **[아이디어 한 줄] → ① `/market-spec`(시장조사·경쟁사 분석·수요검증·PRD 작성: 서브에이전트+WebSearch+Tavily MCP+startup-business-analyst 스킬) → 산출물 `input/spec-draft.md` → ② `/speckit.specify`(SDD) → ③ 구현/검증게이트 → ④ 자동리뷰·머지.** 본 문서는 0단계(①)를 명령·설정 레벨로 엮는다. 0단계 산출물을 기존 `howto-spec-kit-kiro-sdd-2026-06.md`·`howto-automation-glue-ci-parallel-2026-06.md`의 입력으로 헤드리스 체이닝한다.

---

## 1. Claude Code 내부 메커니즘 (외부 도구 불필요) [2026-06-07 확장조사]

핵심 발견: 시장조사→PM 명세 자동화는 **Claude Code에 이미 내장된 기능 조합만으로 구현 가능**하다. 외부 SaaS·별도 API 운영비 없이(WebSearch/WebFetch는 내장) 자율 리서치 에이전트를 세울 수 있다.

### 1.1 서브에이전트 + WebSearch/WebFetch

`.claude/agents/<name>/AGENT.md`의 `tools` 필드에 검색·페치 도구를 부여하면, 그 서브에이전트가 자율적으로 시장·경쟁사를 조사한 뒤 PRD/명세를 작성한다. 리서치 서브에이전트의 **표준 도구셋 = `Read, Grep, Glob, WebFetch, WebSearch`**. [출처: VoltAgent awesome-claude-code-subagents(21k★), 발행일: 2026 / B]

- 내장 **WebSearch/WebFetch**만으로 경쟁사 페이지 크롤·시장 인텔리전스 수집 → **외부 검색 API $0 운영** 실사례(Adspirer, Duotach). [출처: adspirer, duotach, 발행일: 2026 / B]
- 서브에이전트는 메인 컨텍스트와 분리된 자체 컨텍스트 창에서 돌아 토큰 격리 + 병렬화에 유리.

### 1.2 MCP로 검색 강화 (Tavily / Perplexity / Firecrawl)

내장 검색으로 부족할 때 MCP 서버로 보강한다. `.mcp.json`에 등록하고, **서브에이전트별로 스코프(허용 MCP)를 지정**할 수 있어 리서치 에이전트만 Tavily를 쓰게 제한 가능. [출처: code.claude.com/docs/en/agent-sdk/slash-commands, 발행일: 2026 / A스펙]

```bash
# 예: Tavily MCP를 리서치용으로 등록 (stateless → worktree 공유 가능)
claude mcp add tavily -- npx -y tavily-mcp@latest
# Perplexity / Firecrawl도 동일 패턴; 서브에이전트 frontmatter의 tools/mcp 스코프로 제한
```

### 1.3 커스텀 슬래시명령 / 스킬로 다단계 리서치 워크플로 패키징

`.claude/commands/*.md`(슬래시명령) 또는 `.claude/skills/<n>/SKILL.md`(스킬)로 "파일 읽기 → 병렬 리서치 → 표 생성"을 1개 재사용 단위로 패키징한다. `$ARGUMENTS` 치환 + `!`인라인셸로 동적 컨텍스트 주입 지원. [출처: code.claude.com/docs/en/agent-sdk/slash-commands, 발행일: 2026 / A스펙]

- 실증: producttalk `/competitive-research` = **파일 읽기 → 병렬 에이전트 리서치 → 가격·기능 비교표 생성**의 다단계 명령. [출처: producttalk, 발행일: 2026 / B]

### 1.4 병렬 오케스트레이션 / Dynamic Workflows

"리서치 에이전트 3개 생성해 경쟁사 가격 비교" 같은 **한 줄 지시**로 병렬 서브에이전트 팬아웃이 가능하다. [출처: Ollama, timdietrich, 발행일: 2026 / B] Opus 4.8의 **Dynamic Workflows / `/workflows`** 는 수백 개 병렬 서브에이전트 오케스트레이션을 지원한다. [출처: mindstudio, 발행일: 2026 / B]

### 1.5 이미 존재·즉시 사용 가능한 스킬

별도 작성 없이 바로 쓸 수 있는 기획·리서치 스킬이 이미 배포돼 있다.

| 스킬 | 용도 |
|---|---|
| `startup-business-analyst` (서브스킬군) | `market-opportunity`, `market-sizing-analysis`(=TAM/SAM/SOM), `competitive-landscape`(Porter 5 Forces), `business-case`, `financial-projections` |
| `deep-research` | 다중 소스 팬아웃 검색 + 적대적 검증 + 인용 합성 리포트 |
| `brainstorming` | 러프 아이디어 → 설계 정련(질문·대안 탐색) |
| `content-research-writer` | 리서치+인용 기반 문서 작성 |
| `github-repo-search` | 경쟁/유사 OSS 레포 탐색(언어·스타·라이선스 필터) |

[출처: 기존 스킬 카탈로그(아카이브 내 사용 가능 스킬 목록), 발행일: 2026 / A스펙]

### 1.6 Anthropic 공식 "market researcher" 에이전트 팩 (Claude Finance)

Anthropic이 **"market researcher"를 포함한 Claude Finance 사전정의 에이전트 팩**을 Claude Code 플러그인으로 출시 → 시장조사 페르소나를 플러그인 설치만으로 확보 가능. [출처: mindstudio, 발행일: 2026 / B]

### 1.7 PM 페르소나

서브에이전트 시스템 프롬프트 첫 줄에 `"You are a senior PM"` 을 박고 **research-then-specify(조사 후 명세) PRD 패턴**을 지시한다. [출처: haberlah(PRD 패턴), 발행일: 2026 / B] 스스로 개선하는 self-improving PM agent 사례도 있다. [출처: aakashg, 발행일: 2026 / B]

---

## 2. 구체 구현 [2026-06-07 확장조사]

### 2.1 `pm-researcher` 서브에이전트 — `AGENT.md`

`.claude/agents/pm-researcher/AGENT.md`:

```yaml
---
name: pm-researcher
description: >
  Senior PM that researches market demand, validates it, analyzes
  competitors, and writes a PRD/spec draft. Use for the "0단계" before SDD.
tools: Read, Grep, Glob, WebSearch, WebFetch   # 리서치 표준 도구셋(VoltAgent)
# mcp: tavily            # (선택) 검색 강화가 필요할 때만 스코프 부여
model: claude-opus-4-8
---
You are a senior product manager.

Given a one-line product idea, do RESEARCH-THEN-SPECIFY:
1. Use WebSearch/WebFetch to gather market intelligence and crawl
   competitor pages. Validate that real demand exists (cite sources).
2. Build a competitor comparison (pricing + key features) as a table.
3. Estimate TAM/SAM/SOM at a coarse level; flag assumptions explicitly.
4. Write a PRD: problem, target users, demand evidence, scope/non-goals,
   competitor table, success metrics, open questions.
Output a single Markdown PRD. Do NOT write code.
```

> 표준 도구셋 `Read, Grep, Glob, WebSearch, WebFetch` 그대로 차용(VoltAgent awesome-claude-code-subagents). 검색 보강이 필요하면 `mcp: tavily` 스코프만 추가.

### 2.2 `/market-spec` 슬래시명령 — `.claude/commands/market-spec.md`

```markdown
---
description: 아이디어 한 줄 → 시장조사·수요검증·경쟁사분석 → PRD(spec-draft) 산출
argument-hint: <product idea>
allowed-tools: Read, Grep, Glob, WebSearch, WebFetch, Write, Task
---
입력 아이디어: $ARGUMENTS
오늘 날짜: !`date +%Y-%m-%d`
기존 노트(있으면 참고): @input/notes.md

다음을 수행하라:
1. 리서치 서브에이전트 3개를 병렬 생성해 각각
   (a) 시장 수요·트렌드, (b) 경쟁사 가격·기능, (c) TAM/SAM/SOM
   를 조사한다. (startup-business-analyst 스킬 활용 가능)
2. 결과를 병합해 PRD를 작성한다:
   문제정의 / 타깃 / 수요근거(인용) / 범위·비범위 /
   경쟁사 비교표 / 성공지표 / 오픈 퀘스천.
3. 최종 PRD를 `input/spec-draft.md` 로 저장한다(코드 작성 금지).
```

- `$ARGUMENTS`(아이디어 치환) + `!`인라인셸(날짜 주입) + `@`파일참조 = producttalk `/competitive-research`와 동일 패턴(파일읽기→병렬 리서치→표 생성). [출처: producttalk, 발행일: 2026 / B]

### 2.3 병렬 리서치 한 줄 지시 (명령 작성 없이)

명령/스킬을 따로 만들지 않아도 세션에서 한 줄로 팬아웃 가능:

```text
리서치 에이전트 3개 생성해 경쟁사 가격을 비교하고 표로 정리해줘
(각자 다른 경쟁사 묶음을 맡고, 마지막에 하나의 PRD로 병합)
```
[출처: Ollama, timdietrich, 발행일: 2026 / B]

---

## 3. 우리 파이프라인 통합 — "0단계" 신설 + 헤드리스 체이닝 [2026-06-07 확장조사]

SDD(`howto-spec-kit-kiro-sdd-2026-06.md`) **앞에 0단계를 신설**한다. 0단계 산출물 `input/spec-draft.md`(PRD)를 `/speckit.specify`의 입력으로 **헤드리스 체이닝**한다.

```bash
# ── 0단계: 시장조사·수요검증·PRD 생성 (서브에이전트+WebSearch+Tavily MCP+스킬) ──
claude -p "/market-spec 동네 기반 중고 공구 대여 마켓플레이스" \
  --allowedTools "WebSearch" "WebFetch" "Read" "Grep" "Glob" "Write" "Task" \
  --output-format json
#   → input/spec-draft.md (PRD) 산출

# ── 1단계: PRD를 SDD 명세로 체이닝 ──
claude -p "/speckit.specify $(cat input/spec-draft.md)" \
  --allowedTools "Read" "Write" "Edit" \
  --output-format json
#   → 이후 /speckit.plan → /speckit.tasks → 구현 → 검증게이트(glue 문서 §5)
```

- 0단계는 기존 `최소 구성 시퀀스`(glue 문서 부록) **앞에 끼워 넣는** 추가 레이어다 — 기존 1~8단계는 그대로 두고 PRD 생성만 선행.
- 전체 확장 파이프라인:
  **[아이디어 한 줄] → ① `/market-spec`(0단계) → ② `/speckit.*`(SDD) → ③ hook(Stop exit2)+CI(false-green 차단) → ④ `/code-review` 자동리뷰 + 조건부 `gh pr review --approve` & `gh pr merge --auto` → (배포는 후속 `gap-cd-deploy-approval-gates` 문서).**

---

## 4. 단서 (성숙도·위임 한계) [B] [2026-06-07 확장조사]

- 원 조사에서 **"기획"은 의도적 제외 대상**이었고, 완전위임 성숙도는 **0~20%로 전 단계 중 최하위**(가장 미성숙). 산출물(PRD/시장수치) **품질은 입력 프롬프트·근거 검증·사람 큐레이션에 강하게 의존**한다. [출처: aapd-limitations-failure-modes 메모리, 발행일: 2026-06 / B]
- TAM/SAM/SOM·수요 수치는 **환각·과대추정 위험** → 인용 소스 사람 검증 필수(스킬이 표를 만들어 줘도 *수치 책임은 사람*).
- 따라서 0단계는 "**사람이 검토할 PRD 초안 생성기**"로 운용한다(blind 채택 금지). 단, 본 작업의 목표는 성숙도 제고가 아니라 **"통합 가능성·구현 방법"** 입증이며, 위 코드/구성으로 통합은 **즉시 구현 가능(A)**.
- 무효화 조건: 서브에이전트 `tools` 필드 스키마, 슬래시명령 `$ARGUMENTS`/`!`인라인셸 시맨틱, `startup-business-analyst`/`deep-research` 스킬 인터페이스가 신버전에서 바뀌면 해당 절 갱신.

---

## 5. 출처

공식(A스펙/1차):
- code.claude.com/docs/en/agent-sdk/slash-commands — 슬래시명령 `$ARGUMENTS`·인라인셸·서브에이전트 도구/MCP 스코프. [발행일: 2026 / A]
- 아카이브 내 사용 가능 스킬 카탈로그 — `startup-business-analyst`(market-opportunity / market-sizing-analysis=TAM/SAM/SOM / competitive-landscape / business-case / financial-projections), `deep-research`, `brainstorming`, `content-research-writer`, `github-repo-search`. [발행일: 2026 / A스펙]

2차(B):
- VoltAgent — awesome-claude-code-subagents(21k★), 리서치 표준 도구셋 `Read,Grep,Glob,WebFetch,WebSearch`. [발행일: 2026 / B]
- producttalk — `/competitive-research`(파일읽기→병렬 에이전트 리서치→가격·기능 표). [발행일: 2026 / B]
- mindstudio — Anthropic Claude Finance "market researcher" 에이전트 팩(플러그인) / Opus 4.8 Dynamic Workflows·`/workflows`(수백 병렬 서브에이전트). [발행일: 2026 / B]
- Ollama / timdietrich — "리서치 에이전트 3개 생성해 경쟁사 가격 비교" 병렬 한줄 지시. [발행일: 2026 / B]
- haberlah — research-then-specify PRD 패턴 / aakashg — self-improving PM agent. [발행일: 2026 / B]
- adspirer / duotach — 내장 WebSearch/WebFetch로 외부 검색 API $0 운영 시장 인텔리전스 실사례. [발행일: 2026 / B]

연계 문서: `howto-spec-kit-kiro-sdd-2026-06.md`(SDD 입력), `howto-automation-glue-ci-parallel-2026-06.md`(헤드리스·검증게이트), `gap-cd-deploy-approval-gates-2026-06.md`(후속 배포).

---

## tavily 도구별 호출 수
`search: 6 / extract: 1(4 URL) / crawl: 0 / map: 0` (모든 search `start_date=2026-01-01`, 발행일 미확인/2026 미만 소스 폐기)
