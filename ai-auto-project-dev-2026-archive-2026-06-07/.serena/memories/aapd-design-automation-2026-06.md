# aapd D1 설계 자동화 raw 백업 (2026-06-07)

상위 프로젝트: ai-auto-project-dev-2026 / 담당: D1 design-automation
상세 리포트: topics/ai-auto-project-dev-2026/research/design-automation-2026-06.md

## tavily 쿼리 (모두 start_date=2026-01-01)
1. search "spec-driven development AI agents 2026"
2. search "Claude Code plan mode architecture design 2026"
3. search "AI agent software architecture system design generation 2026"
4. search "GitHub spec kit spec-driven development 2026"
5. search "LLM requirements to technical design task breakdown 2026"
6. search "EARS notation spec-driven development AI design quality consistency limitations 2026"
7. extract (advanced): thebcms SDD guide + vibecodingacademy plan mode guide
8. extract (advanced): hidekazu-konishi Claude Code reference + augmentcode what-is-SDD
9. extract (advanced): Anthropic 2026 Agentic Coding Trends Report PDF + augmentcode best-SDD-tools
호출 합계: search 6 / extract 3(URL 6건) / crawl 0 / map 0

## 핵심 사실 + 출처 + 발행일
- SDD가 2026 표준 워크플로우. 2025-09 GitHub Spec Kit 발표 후 2026 상반기까지 Spec Kit/Kiro/Claude Code/Cursor/OpenSpec/BMAD/Tessl/Antigravity 전부 SDD 출시. [thebcms 2026-05-11, B]
- 파이프라인: spec→plan(아키텍처/데이터모델/API계약)→tasks(atomic 분해)→implement. [thebcms 본문추출 2026-05, A; augmentcode 2026-04, A]
- Spec Kit 4명령: /speckit.specify /plan /tasks /implement. MIT Python CLI, 88k stars/129 releases/28 플랫폼(2026-04, 단일출처→B강등권고). [augmentcode]
- Claude Code Plan Mode: read-only 공식모드. 허용 Read/Glob/Grep/WebFetch/WebSearch/Task(ro)/TodoWrite, 차단 Edit/Write/NotebookEdit/Bash. ExitPlanMode로 승인. 계획은 디스크 미기록. Shift+Tab x2 / --permission-mode plan / settings defaultMode. 2026-05 Opus 4.7가 plan reasoning 기본. [hidekazu-konishi 본문추출 2026, A]
- /ultraplan 2026-04 도입(심층 계획). ultrathink ~31,999토큰 사고(아키텍처 결정용). 80/20 plan workflow. [vibecodingacademy 2026 Q1-2, B; cashandcache substack 2026-05, C]
- Kiro 3문서: requirements.md(EARS) / design.md(아키텍처+mermaid 시퀀스+컴포넌트 인터페이스+데이터모델) / tasks.md. EARS→property-based test 자동추출. Bedrock(Claude Sonnet/Amazon Nova 라우팅). [dev.to/aws DEV314 2026, A; augmentcode]
- EARS = Easy Approach to Requirements Syntax: "WHEN [조건] THE SYSTEM SHALL [동작]". INCOSE 품질규칙과 함께 명세 채점. [jamasoftware 2026, B; augmentcode]
- Anthropic 2026 Agentic Coding Trends Report: 엔지니어 역할이 구현자→오케스트레이터(시스템 아키텍처 설계, 에이전트 조정, 품질 평가, 전략적 문제 분해). 단일→다중 에이전트, 작업 horizon 분→일/주. [A, 공식 PDF]
- arXiv:2602.00180 "Spec-Driven Development: From Code to Contract..." AIWare 2026 제출. 전통명세=인간용 vs SDD명세=검증게이트 실행. [2026-02, A]

## 한계 (실사용 신호)
- spec drift: 명세는 잘 읽히나 코드 미구현/테스트 0. [Microsoft Dev 블로그 댓글 2026-01-23, C]
- 비결정성: "어제 되던 게 오늘 안됨", spec-kit 포기 보고. [GitHub Discussion #1686 2026-02-27, C]
- "코드=일회용 재생성" 비전 비현실적 반박. [GitHub Discussion #152 2026-04, C]
- spec→code 비결정적, 업그레이드/유지보수 도전(Thoughtworks 인용). 정적명세 자동동기화 안됨(OpenSpec). Cursor rules=pseudo-spec 검증게이트 없음. [augmentcode/Thoughtworks 2026, B]
- over-specification: 작은 버그픽스에도 과한 명세(Martin Fowler 인용), 비-AWS 워크로드서 Kiro 저하. [augmentcode, B]
- 소규모 작업 ROI 의문. [Reddit r/ClaudeCode 2026-05, C]
- 보완책 living spec: Intent가 명세 양방향 자동갱신, 40만+파일 의미적 의존성 매핑. [augmentcode, B]

## 미확보 정량 데이터
- SDD 전후 설계품질/결함률/재작업시간 측정값 없음(영향 중)
- Spec Kit star/release/플랫폼 수치 단일출처(영향 중, B강등)
- 도구별 채택률 시계열 없음(영향 작음)
- plan mode 설계정확도 벤치마크 없음(영향 작음)

## 기존 메모리 재활용
- dev-spec-8-cli-claude-code-2026-05.md (Claude Code slash command 배경)
- agentic-engineering-patterns-simonwillison-2026-03.md (RPI: Research-Plan-Implement 패턴)
- 신규 검색으로 SDD/plan mode 설계 특화 정보 보강함.

결론 강도: 확정(결론1~4) / 잠정(결론5 정량 심각도). 무효화 조건은 리포트 참조.

## [2026-06-07 확장조사] Research-then-Specify 프론트 단계 추가
- SDD `specify` 앞에 0단계 신설: 서브에이전트+WebSearch/WebFetch+`startup-business-analyst` 스킬로 시장조사→PRD(`spec-draft.md`) 자동 생성 후 `/speckit.specify`에 헤드리스 체이닝 투입.
- 파이프라인: `[아이디어] → /market-spec(PRD) → /speckit.*(기술설계) → CI → /code-review + gh pr merge --auto`
- 구현 근거: VoltAgent 21k★[A], Anthropic Claude Finance 에이전트팩[A], producttalk 실증[B], haberlah PRD 패턴[B]. 성숙도 낮음(완전위임 0~20%), 산출물 품질은 입력·검증 의존[B/C].
