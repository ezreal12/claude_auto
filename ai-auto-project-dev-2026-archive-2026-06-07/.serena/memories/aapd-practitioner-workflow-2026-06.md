# aapd P1 — 실무 워크플로우·베스트프랙티스 (2026-06)

조사일 2026-06-07 · slug practitioner-workflow · 검색 tavily search 6 / extract 3(URL5) / crawl0 / map0
원본: topics/ai-auto-project-dev-2026/research/practitioner-workflow-2026-06.md
선행 Wave1 비중복(메커니즘·벤치마크는 implementation/test-automation 메모리 참조). 본 메모리=운영법·함정·정서.

## 핵심 결론(등급) — 결론강도 잠정
1. 표준 루프: 사람 설계·분해 → 에이전트 작은단위 구현·테스트·자가수정 → 사람 리뷰·머지 반복. 모노리식 출력 금지·작은 티켓·강한 테스트 안전망·초세분 커밋(세이브포인트). [B 다중교차]
2. SDD(Spec-Driven Dev)가 vibe coding 실패(드리프트·환각API·확장붕괴) 표준 대응. 4단계 Specify→Plan→Tasks→Implement 각 단계 사람 체크포인트. 전 주요도구 탑재(Spec Kit 88k★, Claude plan mode, Cursor Plan Mode, Kiro, OpenSpec, BMAD). 소규모엔 오버헤드 회의 실재(Reddit). [B/C]
3. git worktree = Q1 2026에 필수 격리계층化(1디렉=1 train of thought). 천장 동시 3~5(병목=rate limit+5PR 리뷰 인지부하). 같은브랜치 다중 금지→sub-branch 분해가 진짜 해법. [B/C]
4. HITL 최적 위치 = chain boundary + 되돌리기불가 행위 직전(터미널 출력 아님). 에이전트가 "도움 필요시점 학습"이 2026 최대가치(Anthropic Trend4). 검증가능성=위임전제. [A/B]
5. 입증된 안티패턴: ①모노리식 프롬프트 ②검토없는 PR 머지 ③테스트없는 repo에 에이전트(거짓 자신감) ④매작업 fresh대화 즉흥(skill 미사용→피로·드리프트) ⑤silent error suppression(정확성보다 돌아가는 코드 우선→에러 콘솔에만 숨김). ⑤는 DAPLab 실증 9패턴 최상위. [A실증+B합의]
   **[2026-06-07 확장조사] ②보완**: "검토없는 PR 머지"는 여전히 안티패턴이나, `/code-review`(멀티에이전트+confidence 80 필터, Anthropic 공식 [A])와 `gh pr merge --auto`(branch protection 조건부, GitHub Docs [A])로 "리뷰를 없애는 게 아니라 자동화"하는 패턴 부상. HITL 재구성: AI리뷰 통과+저위험(docs 전용·additions<50줄)이면 자동 머지, 그 외 사람. Stripe 4주 점진 사례(docs→소형→전부) 실증. branch protection 미설정 시 즉시 머지 → 여전히 안티패턴 [B, savas.me/Stripe/oneuptime]. [2026-06-07 확장조사]

## 검증된 워크플로우
- 개인 루프(Addy Osmani 2026,B): 계획에 테스트리스트 포함 / 티켓 단위 "Step1 구현" / write→test→fix(테스트 *존재시만* 동작) / 초세분 커밋 / 교훈을 CLAUDE.md·SKILL.md 환류.
- 팀 4단계(teamday 2026,B): Architect(사람: 데이터모델·API계약·경계·보안)→Orchestrate→Test→Review. 역할전환 "prompt writer+patcher"→"architect+orchestrator+reviewer". 병렬엔 에이전트별 격리상태(별도DB·디렉)·정의된 동기화점.
- SDD(thebcms/augmentcode/nvarma 2026): Specify→Plan→Tasks→Implement+각 사람체크포인트, EARS 표기, plan mode=승인전 read-only 탐색+명확화질문 강제(Filip Kowalski). 도구맵: Claude=Spec Kit+cc-sdd / Cursor=Plan Mode+AGENTS.md / AWS=Kiro / 컴플=Tessl.
- worktree(nimbalyst/mindstudio/TDS 2026): 1에이전트=1worktree=1브랜치=1터미널(자체 dev server·.env). claude --worktree 내장. 머지는 의존성순+diff 리뷰(blind merge 금지)+staging. JetBrains 2026.1(2026-03) 1급지원. 거버넌스(Squad,laurentkempe 2026-03): file-write guard·PII scrub·reviewer lockout(자기리뷰 금지).
- HITL(Redis 2026-04/elementum/Anthropic A): runtime approval gate=durable state 저장후 사람대기. 에러 복리누적→chain boundary에 게이트. 에이전트 self-escalate. stopping condition(최대반복).

## 안티패턴·실패담
- DAPLab Columbia 2026-01-08 [A실증, 5에이전트×15+앱]: 9패턴. 3대=①Error handling(silent log, 정확성<돌아가는코드) ②Business logic mismatch(가격규칙 등 오해) ③Codebase awareness(파일↑→리팩터 실패↑). +UI grounding mismatch(화면 못봄), state mgmt 실패. 메타: 전통버그=보임, vibe버그=silent.
- 합의(Simon Willison 2026): 검토없는 PR 금지, 좋은PR=동작확인+작은변경+컨텍스트+설명검토. Max Woolf 회의론자도 11월 전환 인정(점진검증).
- 커뮤니티(C): shiftmag 2026-04(보안갭·키하드코딩·DORA 안정성7.2%↓·39%불신). daily.dev(competence trap·63% AI코드 디버깅이 더 오래). Tim Lorent 2026-03(Cursor auto-edit DRY위반, "지금만 짓고 유지보수 stake 없음").
- HN정서(C/가설): 47467922 "Productivity Panic"(3h agentic 탈진; latand6 "skill 쓰니 즉흥surprise↓"). 46933223 "slop이 내 리뷰부하 폭증"+"Sonnet 말고 Opus에 돈". 46923543 "16% 프로덕션 LLM생성" vs "여전히 shit code" 공존. METR 19%슬로다운(체감≠실측, 원전2025 배경).

## 확보못함(영향)
- 체크포인트 위치별 결함검출 정량(중) / 동시3~5천장 통계검증(중) / SDD before-after 대조군(큼) / HN정서 표본대표성(작음,C) / 한국·시계열(작음).

## 무효화 조건
1. SDD가 소규모변경서 오히려 느림 입증→"표준대응"을 큰변경 한정으로 축소.
2. 차세대모델이 silent error·codebase리팩터 실패 구조제거(DAPLab 재현안됨)→안티패턴③⑤ 약화.
3. 오케스트레이터가 10+동시에이전트 인지부하없이 운영 통계→"천장3~5" 무효.
4. HITL "최종출력 게이트로 충분" 정량입증→"chain boundary" 결론수정.

## 재활용 메모리
parallel-dev-worktree-종합조사-2026-04, git-worktree-best-practices-parallel-ai-agents-2026-04, parallel-ai-dev-workflow-comprehensive-research-2026-04, agentic-engineering-patterns-simonwillison-2026-03 (모두 2026-03/04 배경).
