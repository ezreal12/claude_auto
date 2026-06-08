# AAPD howto — 프론트스테이지: 시장조사·수요검증 → PM 명세 자동화 (raw 백업) 2026-06

조사일 2026-06-07 | slug=howto-frontstage-market-research-pm-spec | 프로젝트=ai-auto-project-dev-2026
tavily: search 6 / extract 1(4URL) / crawl 0 / map 0. 모든 search start_date=2026-01-01.
스코프: 원 조사서 "기획"은 의도적 제외(완전위임 0~20% 최하위). 본건은 그 제외를 계획적으로 되돌려 "통합 방법" 입증. 결론강도=통합 가능(A), 단 산출물 품질·성숙도는 별개(B).

## 1. 내부 메커니즘(외부 도구 불필요)
- 서브에이전트 `.claude/agents/<name>/AGENT.md` tools 필드에 WebSearch/WebFetch(+MCP) → 자율 시장/경쟁사 조사 후 PRD 작성. 리서치 표준 도구셋=`Read,Grep,Glob,WebFetch,WebSearch` [VoltAgent awesome-claude-code-subagents 21k★, B].
- 내장 WebSearch/WebFetch만으로 경쟁사 크롤·시장인텔; 외부 검색API $0 운영 실사례 [adspirer, duotach, B].
- MCP(Tavily/Perplexity/Firecrawl)로 검색강화; .mcp.json, 서브에이전트별 스코프 지정 [code.claude.com/docs/en/agent-sdk/slash-commands, A스펙].
- 슬래시명령 `.claude/commands/*.md` / 스킬 `.claude/skills/<n>/SKILL.md`로 다단계 패키징: `$ARGUMENTS`+`!`인라인셸 동적주입. 실증 producttalk `/competitive-research`=파일읽기→병렬에이전트→가격·기능표 [B].
- 병렬: "리서치 에이전트 3개 생성해 경쟁사 가격 비교" 한줄 [Ollama,timdietrich,B]; Opus4.8 Dynamic Workflows/`/workflows` 수백 병렬 [mindstudio,B].
- 즉시사용 스킬: startup-business-analyst(market-opportunity/market-sizing=TAM·SAM·SOM/competitive-landscape/business-case/financial-projections), deep-research, brainstorming, content-research-writer, github-repo-search [A스펙].
- Anthropic Claude Finance 사전정의 "market researcher" 에이전트 팩 = Claude Code 플러그인 [mindstudio,B].
- PM 페르소나: 시스템프롬프트 "You are a senior PM" + research-then-specify PRD [haberlah,B]; self-improving PM agent [aakashg,B].

## 2. 구현
- pm-researcher AGENT.md: yaml frontmatter `tools: Read,Grep,Glob,WebSearch,WebFetch`(+선택 mcp:tavily), 시스템프롬프트=senior PM, RESEARCH-THEN-SPECIFY 4단계, 출력=PRD only(코드금지).
- `/market-spec` 슬래시명령(.claude/commands/market-spec.md): allowed-tools에 WebSearch/WebFetch/Write/Task, `$ARGUMENTS`=아이디어, `!date`, `@input/notes.md`, 병렬 서브에이전트 3개→PRD→`input/spec-draft.md` 저장.
- 병렬 한줄 지시(명령 없이도 팬아웃 가능).

## 3. 파이프라인 통합(0단계 신설 + 헤드리스 체이닝)
- `claude -p "/market-spec <아이디어>" --allowedTools WebSearch WebFetch Read Grep Glob Write Task` → input/spec-draft.md → `claude -p "/speckit.specify $(cat input/spec-draft.md)"`.
- 전체: [아이디어] → ① /market-spec(0단계) → ② /speckit.*(SDD) → ③ hook Stop exit2+CI(false-green 차단) → ④ /code-review + 조건부 gh pr review --approve & gh pr merge --auto → 배포 후속.
- 기존 glue 문서 부록 1~8단계 앞에 끼워넣는 추가 레이어(기존 불변).

## 4. 단서[B]
- 기획=완전위임 0~20% 최하위·가장 미성숙. PRD/TAM 수치 환각·과대추정 위험 → 인용 사람검증 필수, blind 채택 금지. 0단계=사람검토용 PRD 초안 생성기. 단 통합 자체는 즉시 구현가능(A). [aapd-limitations-failure-modes 메모리, 2026-06, B]

## 출처
공식 A: code.claude.com/docs/en/agent-sdk/slash-commands; 아카이브 스킬 카탈로그(startup-business-analyst/deep-research 등).
2차 B: VoltAgent, producttalk, mindstudio(Claude Finance/Dynamic Workflows), Ollama, timdietrich, haberlah(PRD), aakashg, adspirer, duotach.
연계: howto-spec-kit-kiro-sdd / howto-automation-glue-ci-parallel / gap-cd-deploy-approval-gates.

## tavily 호출수: search 6 / extract 1(4URL) / crawl 0 / map 0. start_date=2026-01-01.
## 결론강도: 통합 가능(A). 무효화: 서브에이전트 tools 스키마/슬래시명령 $ARGUMENTS·인라인셸/스킬 인터페이스 신버전 변경 시 갱신.
