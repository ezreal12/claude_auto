# P1 — 실무 워크플로우·베스트프랙티스 (Practitioner Workflow) 2026

> slug: `practitioner-workflow` · 조사일: 2026-06-07 · 담당: P1 서브 에이전트
> 전체 플랜: `/home/siusiu/docs_project/topics/ai-auto-project-dev-2026/research-plan-2026-06.md`
> 선행(Wave1) 비중복 확인: implementation-automation / test-automation-selfverify / design-automation / llm-coding-tools-landscape 읽음. 본 문서는 **루프의 운영법·함정·커뮤니티 정서**에 집중(메커니즘·벤치마크는 Wave1 참조).

---

## 핵심 결론(등급)

**결론 강도: 잠정 (합의된 프랙티스는 B 다중교차, 커뮤니티 정서는 C)**

1. **2026 실무 표준 루프는 "사람이 설계·분해 → 에이전트가 작은 단위로 구현·테스트·자가수정 → 사람이 리뷰·머지"의 반복**이다. 핵심은 모노리식 출력 금지·작은 티켓 단위·강한 테스트 안전망·초세분화 커밋(게임 세이브포인트처럼). 다수 1차 실무자(Addy Osmani, teamday, Dave Patten)가 동일 구조를 독립 기술. **[B, 다중교차]**

2. **"Spec-Driven Development(SDD)"가 vibe coding의 실패(드리프트·환각 API·확장 시 붕괴)에 대한 업계 표준 대응으로 부상**했고, 2026년 모든 주요 도구(Spec Kit, Claude Code plan mode/skills, Cursor Plan Mode, AWS Kiro, OpenSpec, BMAD)가 자체 SDD 흐름을 탑재. 캐노니컬 4단계 = **Specify → Plan → Tasks → Implement, 각 단계에 사람 체크포인트**. **[B, 다중교차]** 단, 소규모 변경에는 오버헤드가 커서 "할 가치 있나" 회의도 실재(Reddit). **[C]**

3. **git worktree는 2026 Q1에 "파워유저 트릭"에서 "병렬 에이전트의 필수 격리 계층"으로 전환**됐다. 1 작업 디렉토리 = 1 train of thought라는 물리적 제약 때문. 단, **실무 천장은 동시 3~5 에이전트**(병목은 Git이 아니라 모델 rate limit + 5개 PR 동시 리뷰의 인지 과부하). 같은 브랜치 다중 worktree는 Git이 차단 → 작업 분해(sub-branch)가 진짜 해법. **[B/C]**

4. **HITL(human-in-the-loop) 체크포인트의 최적 위치는 "터미널 출력"이 아니라 "체인 경계"와 "되돌리기 불가능한 행위 직전"**이다. 에이전트가 모든 작업을 무작정 시도하기보다 **"도움이 필요한 시점을 학습"하는 것**이 2026 가장 가치있는 발전(Anthropic Trend 4). false-green·silent error 때문에 "테스트 green=완료"만으로는 게이트 불충분(Wave1 D3 연결). **[A/B]**

5. **가장 잘 입증된 안티패턴 묶음**: ① 모노리식 프롬프트(한 번에 거대 출력) ② 검토 안 한 PR 머지 ③ 테스트 없는 코드베이스에 에이전트 투입("다 됐어요" 거짓 자신감) ④ 매 작업을 fresh 대화로 즉흥 처리(skill/재사용 워크플로 미사용 → 피로·드리프트) ⑤ silent error suppression(에이전트가 정확성보다 "돌아가는 코드"를 우선해 에러를 콘솔에만 숨김). ⑤는 컬럼비아 DAPLab의 15개 앱 실증 연구에서 9개 실패 패턴 중 최상위. **[A 실증 + B 합의]**

   > **[2026-06-07 확장조사] 균형 보완 — ②의 재해석**: "검토 안 한 PR 머지"는 여전히 안티패턴이나, **2026 현재 "리뷰를 없애는 것"이 아니라 "리뷰 자체를 자동화"하는 패턴이 부상**했다. `/code-review` 플러그인(멀티에이전트 병렬 감사 + confidence 80 기본 임계값으로 false-positive 필터)이 자동 인라인 코멘트를 게시하고, branch protection(필수 status checks + 필수 승인) 조건 충족 시 `gh pr merge --auto`로 조건부 머지가 가능하다. 즉 안티패턴의 본질은 "무리뷰 머지"이며, AI 리뷰 통과 + 저위험 변경이라면 머지 자동화는 허용되는 설계로 진화 중. **[A, 2026-06-07 확장조사]**

---

## 검증된 워크플로우

### A. 핵심 루프(개인·소규모) — "AI-augmented engineering"
Addy Osmani "My LLM coding workflow going into 2026" [발행일: 2026, B=업계 전문가 1차] 의 골격(HN id=46489061에서 실무자 검증/회의 동시 존재):
1. **계획 단계에서 테스트 계획/리스트를 함께 생성** — "각 단계마다 테스트 또는 테스팅 플랜".
2. **모노리식 출력 금지** — 프로젝트를 티켓으로 쪼개 하나씩("Step 1을 구현하자"). 각 청크는 컨텍스트에 들어가고 사람이 이해 가능한 크기.
3. **write code → run tests → fix 의 타이트 피드백 루프** — "테스트가 *존재할 때만*" AI가 "날아다닌다". 테스트 없으면 에이전트가 깨진 걸 모르고 "sure, all good!".
4. **초세분화 버전관리** — 정상 손코딩보다 더 자주 커밋. 작은 작업/성공 편집마다 명확한 메시지로 commit. "커밋을 게임 세이브포인트처럼". 대담한 리팩터도 롤백 보장으로 부담↓.
5. **학습 내재화** — 프로젝트 교훈을 CLAUDE.md(steering doc)·SKILL.md로 환류(heeki.medium, B).

### B. 4단계 구조(팀·생산) — Architect → Orchestrate → Test → Review
teamday "Complete Guide to Agentic Coding 2026" [발행일: 2026, B] 의 vibe vs agentic 대비표:
- **Phase 1 Architect (사람이 한다)**: 데이터 모델·API 계약·컴포넌트 경계·에러 처리 패턴·보안 요구.
- **Phase 2 Orchestrate**: 에이전트에 구현 위임.
- **Phase 3 Test / Phase 4 Review**: 체계적 리뷰 + 자동 스캐닝.
- 엔지니어 역할 전환: "prompt writer + patcher"(vibe) → **"architect + orchestrator + reviewer"(agentic)**. towardsdatascience도 동일: "코딩 버블에서 오케스트레이션 버블로"[B].
- 병렬화 7원칙: 에이전트별 **격리 상태(별도 DB·디렉토리)** 부여, 정의된 동기화 지점에서만 병합.

### C. Spec-Driven Development(SDD) 캐노니컬 흐름
thebcms "SDD Definitive 2026 Guide" / augmentcode [발행일: 2026, B, 다중교차]:
- **Specify → Plan → Tasks → Implement (각 단계 사람 체크포인트)**. spec이 1급 산출물, 코드는 재생성 가능한 빌드 출력.
- **EARS 표기법**(Easy Approach to Requirements Syntax): 모호한 요구를 테스트 가능·AI 파싱 가능한 5패턴 문장으로.
- 도구 30초 선택 규칙: Claude Code면 Spec Kit + cc-sdd skills / Cursor면 Plan Mode + AGENTS.md / AWS면 Kiro / 감사·컴플라이언스 필요면 Tessl.
- **Claude Code plan mode**가 이 패턴을 강제: 승인 전까지 에이전트를 read-only 탐색 + 명확화 질문으로 제한(nvarma.com [발행일: 2026-03-01, B] — Filip Kowalski "feature spec → 에이전트가 구현 디테일·트레이드오프 인터뷰 후 첫 줄 작성").
- Spec Kit는 88k★, 28개 에이전트 플랫폼 지원(2026-04 기준)[B].

### D. 병렬 멀티에이전트(git worktree) 운영
nimbalyst·mindstudio·augmentcode·towardsdatascience [모두 2026, B, 다중교차]:
- **1 에이전트 = 1 worktree = 1 브랜치 = 1 터미널**(자체 dev server·.env·node_modules). 형제 디렉토리 또는 `.worktrees/`. `claude --worktree` 네이티브.
- **용도 = 서로 다른 브랜치의 병렬 작업**. 같은 브랜치 다중 worktree는 Git이 차단·커밋 짓밟힘 → **상위 작업을 sub-branch로 분해**(feat/redo-nav, -table, -auth)가 진짜 해법.
- **머지는 의존성 순서로**, 머지 전 반드시 diff 리뷰("blind merge 금지"), staging 브랜치로 통합.
- **천장 3~5 동시 에이전트**(towardsdatascience 실측): 병목은 model rate limit + 5 PR 동시 리뷰 인지 과부하.
- IDE 격차: JetBrains 2026.1(2026-03)에서야 1급 worktree 지원, VS Code는 2025-07. 구버전은 CLI(`git worktree list`)를 권위 소스로.
- 거버넌스 사례(Squad, laurentkempe 2026-03-31, B): `.squad/`에 상태 커밋, **file-write guard**(에이전트 충돌 방지)·**PII 스크러빙**·**reviewer lockout(자기 작업 자기 리뷰 금지)** — "다중 에이전트를 자신감 있게 돌리는 실질 안전장치".

### E. HITL 체크포인트 배치(어디에 사람을 두나)
- **체인 경계 + 되돌리기 불가 행위 직전**(Redis "AI Human in the Loop" [발행일: 2026-04-23, B]): runtime approval gate는 워크플로를 멈추고 durable state를 저장→사람 승인 대기. "에러는 다단계에서 복리로 누적되므로 HITL은 최종 출력이 아니라 chain boundary에 둬야 효과적".
- **에이전트가 스스로 escalate**(Anthropic 2026 Agentic Coding Trends Report, Trend 4 [발행일: 2026, A=1차]): "가장 가치있는 발전 = 에이전트가 모든 task를 무작정 시도하지 않고 *도움이 필요한 시점을 학습*". 사람은 "easily verifiable·잘 정의된·반복적" task를 위임하고 설계·조직맥락·taste를 유지. → **검증 가능성이 위임의 전제조건**(Wave1 D3와 일치).
- HITL은 "break-glass 패닉 버튼"이 아니라 **연속 피드백 루프**로 진화(elementum, B). 시뮬레이션에서 다단계 task 실패율 ~70% → 구조적 사람 감독 부재가 공통 요인.
- HITL = 어떤 패턴에든 삽입 가능한 cross-cutting modifier + "stopping condition(최대 반복 횟수)"으로 통제(augmentcode 패턴 카탈로그, B).

#### [2026-06-07 확장조사] PR 리뷰·머지 자동화 — HITL 위치 정교화
2026년 PR 단계의 HITL은 "사람이 항상 리뷰"에서 **"AI 리뷰 통과 + 저위험이면 머지 자동, 그 외 사람"** 으로 분화가 시작됐다. 구현 경로와 안전장치:

**리뷰 자동화 경로(4가지):**
- **(1) `/code-review` 플러그인** (Anthropic 공식, `anthropics/claude-code` 내장, Boris Cherny [발행일: 2026, A]): 다수 서브에이전트 병렬 관점별 감사 + confidence scoring(기본 임계값 80)으로 false-positive 필터 → `gh` CLI로 PR 인라인 코멘트. `--comment` 옵션. 임계값·관점은 `commands/code-review.md`에서 조정.
- **(2) `claude-code-action@v1`** (GitHub Actions, `on: pull_request types:[opened,synchronize]` [발행일: 2026, A=공식 docs]): 프롬프트 `/code-review:code-review <repo>/pull/<num>` 또는 자유 리뷰 프롬프트로 자동 코멘트 게시. `@claude review` 수동 트리거 병행.
- **(3) Code Review 제품** (claude.ai admin 활성화): PR 열림/푸시마다 Anthropic 인프라 멀티에이전트 + verification 단계로 false-positive 제거 후 인라인 코멘트. 가장 정교한 자동화 경로.
- **(4) 헤드리스 한 줄**: `gh pr diff $PR | claude -p --max-turns 3 --max-budget-usd 1.50 "리뷰"` (Trigger.dev [발행일: 2026, B]). `/ultrareview`(클라우드 멀티에이전트 딥리뷰, 2026-04 Pro/Max).

**머지 자동화(branch protection 기반):**
```bash
# 에이전트가 리뷰 후 조건부 승인+자동머지 활성화
gh pr review --approve "$PR_URL"
gh pr merge --auto --squash "$PR_URL"
# --auto = 즉시머지 아님. branch protection 조건(CI 통과 + 필수 승인 수 + 최신 base) 충족 시 GitHub가 자동 머지
```
- **사전 1회 설정**: repo Settings > General > Allow auto-merge ON + Settings > Branches > branch protection(required status checks=CI, required approvals=1). 미설정 시 즉시 머지됨 — **안전장치 없는 즉시 머지는 여전히 안티패턴**.
- **에이전트가 PR 생성과 동시에 auto-merge 활성화** 패턴(savas.me [발행일: 2026, B]): `gh pr create` 시 reviewer 추가 + auto-merge on → CI 통과하면 수동 머지 단계 없이 자동 머지. 에이전트에 별도 GitHub App 아이덴티티 부여 권장.

**조건부 게이트(저위험 한정 → 점진 확장):**
| 조건 | 자동 처리 | 사람 처리 |
|------|-----------|-----------|
| docs 전용 경로 변경 (`paths-filter`) | 승인+머지 자동 | — |
| additions < 50줄 + `/code-review` confidence ≥ 80 | 승인+머지 자동 | — |
| 그 외(기능·보안·DB 스키마 변경) | 리뷰 코멘트만 | 사람 최종 승인 |
- Stripe 사례: 4주 점진(docs 전용 → 소형 변경 → 승인된 전부) [발행일: 2026, B=blog.pullnotifier/Stripe].
- `on: pull_request_review approved → gh pr merge --auto` 패턴으로 조건부 연결.
- **단서**: private repo auto-merge는 GitHub Pro/Team 이상; branch protection 없으면 안전장치 없이 즉시 머지됨 [GitHub Docs, A].

**HITL 재구성**: "PR 게이트 = 항상 사람" → **"AI 리뷰(confidence 80+) + 저위험 변경 → 자동 / 고위험·신규 기능 → 사람"** 의 이분화. 리뷰 *존재* 여부가 아니라 리뷰 *수행자와 임계값*이 설계 변수로 이동. [2026-06-07 확장조사]

---

## 안티패턴·실패담

### 실증 연구 — 컬럼비아 DAPLab "9 Critical Failure Patterns of Coding Agents" [발행일: 2026-01-08, A=학술 실증]
5개 SOTA 에이전트로 15+개 앱을 vibe-coding, 수백 건 실패를 9패턴으로 분류. **3대 핵심 발견**:
1. **Exception & Error Handling(Cat 9)**: 에이전트가 **정확성보다 "돌아가는 코드"를 우선 → 에러를 사용자에게 알리지 않고 콘솔에만 silent log**. (예: "Generating..."에 멈춘 채 실제 에러는 dev console에 숨음 — vibe coder는 거길 안 봄). ← false-green/silent failure의 실무 발현.
2. **Business Logic Mismatch(Cat 3)**: 사용자 제약(가격 규칙 등)을 오해, 기존 앱에 잘못 결선.
3. **Codebase Awareness & Refactoring(Cat 8)**: **파일 수가 늘수록 실패 증가** — 리팩터 시 일부 컴포넌트 변경을 빠뜨리거나 섞음. (Wave1 D2 "지저분한 repo→지저분한 에이전트"와 일치)
- 기타: Presentation/UI grounding mismatch(에이전트는 화면을 못 봐 공간 요청을 못 옮김), State management 실패(드래그 정렬 등 공유 상태 미동기화).
- 메타 통찰: **전통 버그는 보이지만(crash·red text) vibe 버그는 silent** → 디버깅·배포가 비전문가에게 접근 불가.

### Simon Willison 정리한 합의 안티패턴 [발행일: 2026-03, B / 원전 2026-02]
- 검토 안 한 코드로 PR 올리기 금지. 좋은 에이전틱 PR = 동작 확인 + 작은 변경 + 컨텍스트 제공 + PR 설명 검토(메모리 agentic-engineering-patterns 재활용).
- Max Woolf "AI agent coding skeptic tries..." (Simon 링크, 2026-02-27): 회의론자도 "11월에 코딩 에이전트가 좋아졌다" 인정 — 단 야심을 점증(scraper→rustlearn)시키는 *점진적 검증* 방식.

### 커뮤니티 실패담·정서(HN/Reddit/블로그)
- **shiftmag "Vibe Coding Mistakes"** [발행일: 2026-04-29, C]: "거의 항상 작동하다 안 작동한다." 보안 갭 누적(API 키 하드코딩·미살균). DORA: AI 채택이 배포 안정성 7.2%↓, 39%가 AI 코드 거의 불신하나 거의 모두 사용.
- **daily.dev "Vibe Coding in 2026"** [발행일: 2026, C/일부 2025배경]: junior의 "competence trap"(환각 API·복잡 버그 디버그 불가). **63%가 AI 코드 디버깅에 손코딩보다 더 시간 소모** 보고. Tim Lorent(2026-03): Cursor auto-edit가 DRY 위반·중복 상태관리 양산 — "AI는 *지금*을 위해 짓지 *나중*을 위해 짓지 않는다, 유지보수에 stake가 없다".
- **stackoverflow.blog "worst coder"** [발행일: 2026-01-02, C]: 비개발자가 Bolt로 앱 → red error 못 고침, "버전" 개념 오해 등 — 코드 이해 없는 vibe의 바닥.

### HN 정서(2026, 모두 C "[가설]" — 단 다수 정성 교차)
- **"Great Productivity Panic"**(id=47467922): "3시간 agentic 후 정신적 탈진" — 속도·결정량 폭증. **latand6**: "매 작업 즉흥하는 에이전트가 피로의 원인. **skill을 쓰니 검증된 프로세스를 따라 surprise가 준다**" → 안티패턴(즉흥)↔프랙티스(skill 재사용) 대조 실증.
- **"Eight more months of agents"**(id=46933223): "all AI output is slop"(거짓) vs "AI가 sloppy people의 sloppy work를 가능케 함"(참)의 스펙트럼. 핵심 불만 = **타인의 AI slop이 내 리뷰 부하를 폭증**시킴. 비용담: "싼 Sonnet 쓰지 말고 Opus에 돈 써라".
- **"Coding agents replaced every framework"**(id=46923543): "16% 프로덕션 코드가 LLM 생성"(실사용) vs "여전히 shit code 양산"(회의) 공존. "코드는 항상 부채, 코드 많으면 문제 많다".
- **METR 19% 슬로다운**(daily.dev·thuvu 인용, 원전 2025): 숙련 개발자가 *체감*은 20% 절약이나 *실측*은 19% 느려짐(복잡 task·AI 수용 ~50%·정리 부담). → "체감≠실측" 경계. (2025 연구이나 2026 담론에서 반복 인용 → 배경)

---

## 상세 근거 ([발행일] + A/B/C)

| 주장 | 출처 | 발행일 | 등급 |
|------|------|--------|------|
| 9개 실패 패턴(silent error 1위, 파일↑→리팩터 실패↑) | DAPLab Columbia (15+앱 실증) | 2026-01-08 | **A** |
| 에이전트가 도움 필요 시점 학습 = 최대 가치 / 검증가능성=위임전제 | Anthropic 2026 Agentic Coding Trends Report (Trend 4) | 2026 | **A** |
| 핵심 루프(작은 티켓·테스트 안전망·초세분 커밋) | Addy Osmani LLM workflow | 2026 | B |
| 4단계 Architect→Orchestrate→Test→Review | teamday Complete Guide | 2026 | B |
| SDD 4단계(Specify→Plan→Tasks→Implement)+EARS+도구맵 | thebcms / augmentcode / nvarma | 2026 / 2026-03 | B(다중) |
| plan mode = read-only 탐색+명확화 질문 강제 | nvarma.com (Filip Kowalski 인용) | 2026-03-01 | B |
| worktree 천장 3~5, 병목=rate limit+리뷰 인지부하 | towardsdatascience | 2026 | B |
| worktree가 Q1 2026 필수 격리계층化 / 같은브랜치 차단→분해 | nimbalyst / mindstudio / TDS | 2026 | B(다중) |
| Squad 거버넌스(file-write guard·PII scrub·reviewer lockout) | laurentkempe | 2026-03-31 | B |
| HITL은 chain boundary·되돌리기불가 직전 / durable state gate | Redis / elementum / augmentcode | 2026-04~ | B(다중) |
| 탈진·skill로 즉흥 줄이기 / slop이 리뷰부하 폭증 | HN 47467922, 46933223 | 2026(74·3개월전) | C[가설] |
| 63% AI코드 디버깅이 더 오래 / "지금만 짓는다" | daily.dev / Tim Lorent | 2026 / 2026-03 | C |
| 보안갭(키 하드코딩)·DORA 안정성↓ | shiftmag | 2026-04-29 | C |
| `/code-review` 플러그인(멀티에이전트+confidence 80 필터) 인라인 코멘트 자동화 [2026-06-07 확장조사] | Anthropic `anthropics/claude-code`, Boris Cherny | 2026 | **A** |
| `claude-code-action@v1` GitHub Actions 자동 리뷰 [2026-06-07 확장조사] | Anthropic 공식 docs (github-actions) | 2026 | **A** |
| `gh pr merge --auto` + branch protection 조건부 자동 머지 [2026-06-07 확장조사] | GitHub Docs auto-merge (공식) | 2026 | **A** |
| 에이전트 PR 생성+auto-merge on 패턴 / Stripe 4주 점진 [2026-06-07 확장조사] | savas.me / blog.pullnotifier(Stripe) / oneuptime / zonca | 2026 | B(다중교차) |

> **다중교차 충족 예시(주장: "작은 단위 + 테스트 안전망이 핵심 운영법")**: ① Addy Osmani(1차 실무) ② teamday 4단계(독립) ③ DAPLab 실증(테스트·작은 범위 부재 시 실패 폭증) — 3개 독립 출처 일치 [B→A 근접].
> **무료 OSS 위협 평가(이 주제는 "운영법"이라 제품 아님 — 도구 관점)**: Spec Kit(88k★, 무료·model-agnostic), grove(captainsafia, 무료), Squad(OSS), `claude --worktree`(내장) 등 **운영 프랙티스를 떠받치는 핵심 도구 다수가 무료 OSS** → 워크플로 자체의 차별화는 도구가 아니라 *규율(discipline)*에 있음(apexfintech: "differentiator는 누가 AI를 쓰냐가 아니라 누가 *잘* 쓰냐").

---

## tavily 도구별 호출 횟수
- `tavily_search`: 6회 (모두 start_date="2026-01-01": ①design-to-test best practices ②SDD plan mode DX ③parallel worktree ④HITL anti-patterns ⑤HN 정서 ⑥vibe coding 실패담)
- `tavily_extract`: 3회 / URL 5개 (DAPLab+TDS / thebcms+augmentcode / teamday+laurentkempe)
- `tavily_crawl`: 0회
- `tavily_map`: 0회
- **serena 메모리 선확인·재활용**: Grep 1회 → parallel-dev-worktree-종합조사, git-worktree-best-practices, parallel-ai-dev-workflow-comprehensive, agentic-engineering-patterns-simonwillison 4건 재활용(2026-03/04 배경, 본 조사 2026 시점 갱신과 교차).

---

## 확보 못한 정량 데이터(영향도)
- **체크포인트 위치별 효과의 정량 측정**(어디 게이트가 결함을 가장 많이 잡나) — 부재. Redis "chain boundary가 낫다"는 정성. 영향: **중간**.
- **"동시 3~5 에이전트가 천장"의 통계적 검증** — towardsdatascience 단일 실무자 실측. 분포·작업유형별 차이 부재. 영향: **중간**.
- **SDD 도입의 생산성/결함률 before-after 대조군** — 부재(전부 정성·벤더). "오버헤드 가치 있나"(Reddit) 회의에 정량 답 못 함. 영향: **큼**.
- **HN/Reddit 정서의 표본 대표성** — 자기선택 표본, 정량화 불가 → 전부 C. 영향: **작음**(정성 보조용).
- **한국 실무자 워크플로 데이터** — 부재. 영향: 작음(글로벌 도구 중심 주제).
- **검색량/채용 시계열** — 본 P1 주제 특성상 미시도. 영향: 작음.

---

## 결론 강도 + 무효화 조건

**결론 강도: 잠정** (합의 프랙티스 B 다중교차 견고, 실패패턴 1건 A 실증, 정서 C).
- 근거 집계: A ~2건(DAPLab 실증, Anthropic Trend 4), B ~9건(다중교차 운영법·SDD·worktree·HITL), C ~8건(HN/Reddit/블로그 정서·정량).
- 확정에 근접한 부분: "작은 단위+테스트 안전망+사람 리뷰의 반복"이 표준 루프, "검토 안 한 PR 머지 금지"·"silent error suppression"이 핵심 안티패턴(A 실증+B 합의). **[2026-06-07 확장조사] 단, "검토 안 한 PR 머지 금지"는 "AI 리뷰 자동화(confidence 80+)+branch protection 기반 조건부 자동 머지"로 정교화됨 — 리뷰의 *폐기*가 아니라 리뷰의 *자동화*.**
- 잠정인 부분: SDD의 *순효과*(오버헤드 대비), HITL 게이트 *최적 위치*, 동시 에이전트 *천장 수치*.

**무효화 조건:**
1. SDD before-after 대조 연구가 **소규모 변경에서 SDD가 오히려 느림**을 입증 → "SDD=업계 표준 대응" 결론을 "큰 변경에 한정"으로 축소.
2. 차세대 모델이 silent error suppression·codebase-scale 리팩터 실패를 구조적으로 제거(DAPLab 패턴 재현 안 됨) → 안티패턴 ③⑤ 약화, "사람 리뷰 게이트 필수" 완화.
3. 멀티에이전트 오케스트레이터가 reviewer lockout·동기화를 자동화해 **10+ 동시 에이전트가 인지부하 없이** 검증된 통계로 운영 → "천장 3~5" 무효화.
4. HITL 위치별 결함 검출률의 정량 연구가 "최종 출력 게이트로 충분"을 보이면 → "chain boundary에 둬야" 결론 수정.
