# aapd X1 — 주변 맥락(저비중): 앱빌더·멀티에이전트·배포운영 2026-06

**조사일:** 2026-06-07 | slug=context-peripheral | 프로젝트=ai-auto-project-dev-2026
**비중:** 🔵 저비중(압축). 핵심 루프(설계→구현→테스트)와의 "관계"만.
**상세본:** topics/ai-auto-project-dev-2026/research/context-peripheral-2026-06.md
**검색 쿼리(모두 start_date=2026-01-01):** vibe coding app builder 2026 Lovable v0 Bolt · multi-agent orchestration software dev 2026 production · AI automated deployment CD AIOps agent 2026

## 핵심 요약(등급)
1. **앱빌더·바이브코딩**: 2026 시장 통합·엔터프라이즈화(Lovable/Bolt/v0/Replit/Base44/Retool). "median vibe-coded app fails first security audit". 핵심 루프의 **앞단(요구→프로토타입)**, 별개. [B]
2. **멀티에이전트 오케스트레이션**: LangGraph(v1.0 GA 2025-10, 체크포인팅)·AutoGen→AG2(45K⭐, MS재편후 OSS)·CrewAI·클라우드매니지드(Azure Foundry/Bedrock AgentCore/Vertex). 핵심 루프의 **엔진/하부구조**. 진짜 병목=모델품질 아닌 **상태관리·관측성**(Meta hibernate-and-wake, LinkedIn 관측시스템 2개). [A/B]
3. **배포·운영 AIOps**: 에이전틱 AIOps=관찰→자율조치(self-healing). 시장 $47.29B 2026(CAGR 22.95%, GlobalGrowthInsights). 핵심 루프의 **하류(배포 이후)**, "DevOps 안전망". [B]

## 3영역 핵심루프 접점 + 제외 이유
- **앱빌더**=루프 입력(프로토타입) 생성, 핵심루프가 출력 검증하는 보완관계. 제외이유: 비개발자 타깃·범위 다름 + Antigravity/Cursor/Claude Code는 D4에서 다룸(중복).
- **멀티에이전트**=Planner-Generator-Evaluator 분업 엔진. 핵심 도구들(Claude Agent Teams/Codex worktree/Antigravity 서브에이전트)이 이미 내장 → 범용 프레임워크 직접구축은 결이 다름.
- **배포운영**=릴리스 이후 단계라 루프 밖. Copilot PR/CI, Devin PR이 루프 끝에서 CD와 만나는 지점.

## 상세 근거([발행일]+등급)
- 바이브코딩 통합·보안감사 실패: morphllm.com [2026-04, B]; till-freitag [2026-02, B]
- v0 2026-02 풀스택화(Git/DB/agentic): morphllm [2026-02, B]
- LangGraph 체크포인팅·supervisor 1급, v1.0 GA 2025-10: augmentcode(extract); jetbrains [2026-06, A]
- AutoGen→AG2 45K⭐ MS재편후 OSS, Novo Nordisk 프로덕션: redwerk; augmentcode [2026, A스타/B]
- 멀티에이전트 병목=상태관리·관측성(Meta/LinkedIn): augmentcode(extract) [2026, A]
- AIOps $47.29B 2026 CAGR 22.95%: datacouch(GlobalGrowthInsights 인용) [2026, B 2차]
- 에이전틱 AIOps=관찰→자율조치, DevOps 안전망: aisera/ir.com/openobserve [2026, B]
- "AI에이전트가 CI/CD 대체" 담론(병목=신뢰): LinkedIn post [2026, C 개인의견]

### 참고(2025 배경)
- Planner-Generator-Evaluator GAN영감 패턴: serena `harness-engineering/multi-agent-architecture-2026-04` 재활용. 단일에이전트 실패=컨텍스트불안·자기평가편향.

## tavily 도구별 호출 횟수
search 3 / extract 1 / crawl 0 / map 0. serena 재활용: aapd-llm-coding-tools-landscape(D4 중복회피), harness multi-agent(이론배경).

## 결론 강도
잠정(저비중·맥락용, 깊이 얕음). 근거 A 2 / B 6 / C 1.
무효화 조건: 앱빌더가 자율검증 내재화→핵심루프 흡수 시 재분류 / 에이전틱 AIOps가 배포前 테스트로 상류 침투 시 접점 재평가.

## [2026-06-07 확장조사] 범위 확장 — 2개 영역 핵심루프 통합 경로 확보
- **앞단 확장(0단계 신설):** 시장조사·요구발굴→PM명세 자동화를 Claude Code 서브에이전트+WebSearch/WebFetch/Tavily MCP+`startup-business-analyst` 스킬로 핵심루프에 직접 통합. `/market-spec` 슬래시명령→`input/spec-draft.md`(PRD)→`/speckit.specify` 헤드리스 체이닝. Anthropic 공식 Claude Finance "market researcher" 에이전트 팩 존재. [A, tavily search 6+extract 4, 발행일: 2026-06]
- **뒷단 확장(4단계 신설):** PR 자동리뷰(`/code-review` 플러그인, confidence 임계값 80, 병렬 서브에이전트)+조건부 머지(`gh pr review --approve` + `gh pr merge --auto --squash`, branch protection 충족 시 GitHub 자동 머지). 리뷰를 보존하면서 머지 자동화(원 안티패턴 "리뷰 없는 머지"와 구분). branch protection 사전 설정 선결 조건. [A, 발행일: 2026-06]
- **전체 파이프라인:** `[아이디어] → ① /market-spec → ② /speckit.*(SDD) → ③ hook+CI → ④ /code-review + gh pr merge --auto`
