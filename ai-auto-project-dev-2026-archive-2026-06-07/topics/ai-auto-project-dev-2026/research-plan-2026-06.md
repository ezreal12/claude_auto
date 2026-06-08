# 📋 조사 플랜 (v2): 2026년 "LLM 도구 기반 설계→구현→테스트 자동화" 트렌드

> **작성일:** 2026-06-07 (v2 개정)
> **주제(개정):** **Claude Code 등 LLM 도구를 이용해 "프로젝트 설계부터 개발 완료(테스트 포함)까지" 자동화**하는 2026년 트렌드
> **방식:** 주제/관점/조사내용별 서브 에이전트 **병렬 디스패치** + 적대적 검증 + 종합
> **로드한 스킬:** `using-superpowers`, `content-trend-researcher`, `deep-research`(방법론만 차용)

---

## 0. 확정된 조사 범위 (v2 — 비중 재조정)

| 항목 | 확정 내용 |
|------|----------|
| 🎯 **핵심 초점(대폭 강화)** | **LLM 도구(Claude Code 등)로 "설계 → 구현 → 테스트 → 개발 완료" 자동화** — 이 엔지니어링 루프를 가장 깊게 |
| ❌ **제외** | **기획(비즈니스 아이디어·요구사항 발굴)** — 조사 대상에서 뺀다 |
| 🔻 **저비중(맥락만)** | 앱빌더·바이브코딩 / 멀티에이전트 오케스트레이션 / 배포·운영 — 핵심 루프와의 "관계"만 |
| 🔴 **시점 필터 (1순위 제약)** | **모든 자료 2026년 발행 기준. 2025년 이전 작성물은 전부 엄격 필터링·제외** |
| **지역** | 글로벌 중심 |
| **산출물** | 상세 `.md` 파일만 (PDF 생략) |
| **핵심 관점** | ① 기술/실무자 관점 ② 생산성/ROI 실증 데이터 |

**비중 배분(목표):** 🎯 핵심 루프 **약 70%** / 📊 효과·근거 **약 25%** / 🔻 주변 맥락 **약 5%**

---

### [2026-06-07 확장조사] v3 범위 확장 — 프론트(시장조사→PM명세) + 백(PR 자동리뷰→자동머지)

> **확장 배경:** v2까지는 "기획"을 의도적으로 제외하고 코딩 핵심 루프(설계→구현→테스트)에 집중하였으며, "리뷰 없는 PR 머지"는 안티패턴 1순위로 지정되어 있었다. 그러나 구현 단계에서 **사용자가 성숙도보다 "통합 가능성·구현 방법"을 우선**한다는 명시적 지시에 따라, 다음 두 영역을 범위에 추가한다.

| 확장 영역 | 원래 상태 | v3 변경 | 신뢰도 |
|-----------|-----------|---------|--------|
| **(1) 시장수요 조사·검증 → PM 명세 자동화** (프론트) | ❌ 제외("기획" 범주) | ✅ **추가**: Claude Code 서브에이전트+WebSearch/WebFetch+Tavily MCP+startup-business-analyst 스킬로 구현 가능 확인. SDD 앞에 "0단계: `/market-spec`" 신설 → 산출물 `input/spec-draft.md`(PRD)를 `/speckit.specify` 입력으로 헤드리스 체이닝 | A |
| **(2) PR 자동리뷰 + 조건부 자동머지** (백) | ❌ 안티패턴(리뷰 없는 머지) | ✅ **추가**: 리뷰는 Claude Code(`/code-review` 플러그인·GitHub Actions `claude-code-action@v1`·Code Review 제품), 머지는 `gh pr review --approve` + `gh pr merge --auto --squash`(branch protection 필수 조건 충족 시 GitHub 자동 머지). confidence 게이트·저위험 경로 조건부 적용 | A |

**확장 후 전체 파이프라인:**
```
[아이디어 한 줄]
  → ① /market-spec  (시장조사·검증·PRD: 서브에이전트+WebSearch+Tavily MCP+startup-business-analyst)
  → ② /speckit.*   (SDD: 기존 핵심 루프 진입점)
  → ③ hook(Stop exit2) + CI  (false-green 차단: 기존)
  → ④ /code-review 자동리뷰 + 조건부 gh pr review --approve & gh pr merge --auto
  → (배포는 후속 범위)
```

**주의사항:**
- (1) 완전위임 성숙도는 0~20% 수준으로 가장 미성숙. 산출물 품질은 입력 품질·사람 검증에 의존. 본 확장은 "가능 여부"와 "구현 방법"에 초점을 둠. [신뢰도 B — 성숙도 평가]
- (2) private repo 자동머지는 GitHub Pro/Team 이상 필요. branch protection 미설정 시 즉시 머지(안전장치 없음) — 반드시 사전 1회 설정 필수(`Settings > General > Allow auto-merge` + branch protection rules).
- 출처: `code.claude.com/docs/en/github-actions`, `code.claude.com/docs/en/code-review`, GitHub Docs auto-merge, savas.me, VoltAgent awesome-claude-code-subagents [발행일: 2026-06], producttalk competitive-research 실증사례 [발행일: 2026-06]

---

## 1. 핵심 방법론 (모든 서브 에이전트 공통 준수) — v1과 동일

### 1-1. 🔴 2026년 시점 필터링 (최우선)
- `tavily_search` 호출 시 `start_date: "2026-01-01"` 필수. 필요 시 `topic:"news"`+`days`.
- 쿼리 텍스트에 `"2026"` 토큰 명시.
- `tavily_extract`로 본문 확보 후 **발행일 직접 확인** → 2026 미만이면 **즉시 폐기**.
- 인용마다 `[발행일: 2026-MM]` 병기. 발행일 불명은 신뢰도 **C** 강등.
- 2025년 자료는 비교·배경용으로만, 별도 `### 참고(2025년 배경)` 절에 격리(결론 근거 사용 금지).

### 1-2. tavily 4도구 단계 활용
`search`(발견) → `extract`(본문 통째) → `map`+`crawl`(도메인 스캔). 결과 파일에 **도구별 호출 횟수** 의무 기재.

### 1-3. 검색 전 serena 메모리 선확인
기존 2026 메모리 우선 조회 후 없을 때만 검색:
`agentic-engineering-patterns-simonwillison-2026-03`, `parallel-ai-dev-workflow-comprehensive-research-2026-04`, `antigravity-*`(2026-02), `cursor-ide-git-worktree-parallel-dev-2026-04`, `claude-code-git-worktree-parallel-dev-2026-04`, 토픽 `agentic-engineering-patterns`/`antigravity-vibe-coding`/`cursor-vibe-coding-test-automation`.

### 1-4~1-6. 검색 후 즉시 백업 / A·B·C 신뢰도 / 출처 3개 교차 / 정량·시계열 의무 시도
(CLAUDE.md 규칙 2·3·6·10 동일 적용. 미확보 정량데이터는 영향도와 함께 명시.)

---

## 2. 서브 에이전트 팬아웃 설계 (v2 — 핵심 루프 중심으로 재편)

총 **10개 조사 + 1개 검증**. 핵심 루프에 에이전트를 집중 배치.

```
WAVE 1 (병렬 6개) ─ 핵심 발굴            WAVE 2 (병렬 4개) ─ 심화·근거·맥락
🎯 D1 설계 자동화                          🎯 P1 실무 워크플로우·베스트프랙티스
🎯 D2 구현 자동화                          📊 P2 생산성/ROI 실증
🎯 D3 테스트 자동화·자가검증               📊 P3 한계·실패모드·리스크
🎯 D4 LLM 코딩도구 지형(설계~테스트)       🔻 X1 주변 맥락(앱빌더·멀티에이전트·배포)
📊 Q1 정량·시계열
📊 Q2 벤치마크·평가
                         │
                         ▼  WAVE 3 (메인 + 검증)
                메인: 00-종합리포트   /   🕵️ V1 적대적 검증 → 01-검증리포트
```

> **🎯 = 핵심 루프(5개, 최고 비중) / 📊 = 효과·근거(4개) / 🔻 = 보조 맥락(1개, 저비중)**
> 핵심 루프를 v1 대비 1→3개(설계·구현·테스트 분리)로 쪼개 **깊이를 3배** 확보.

### 공통 출력 규칙
- 상세 리포트: `topics/ai-auto-project-dev-2026/research/{slug}-2026-06.md`
- 메모리 백업: `.serena/memories/aapd-{slug}-2026-06.md`
- 필수 절: ① 핵심결론(등급) ② 상세근거+인용([발행일]) ③ tavily 도구별 호출수 ④ 미확보 정량데이터 ⑤ 결론강도(확정/잠정/가설)+무효화조건

---

## 3. 서브 에이전트별 상세 조사 지시 + 쿼리

### 🎯 D1 — 설계 자동화 (Design)  ★핵심
**slug:** `design-automation`
**목표:** LLM 도구가 (주어진 요구사항으로부터) **기술 설계·아키텍처·작업 분해**를 자동 생성하는 2026 현황. *기획(아이디어)은 제외, 기술 설계부터.*
**기준(5+):** ① spec-driven development(명세 주도 개발) 부상 ② Claude Code plan mode 등 "계획 먼저" 방식 ③ 아키텍처/시스템 설계 자동 생성 수준 ④ 작업 분해(task breakdown) 자동화 ⑤ 설계 품질·일관성 한계 ⑥ 도구별 설계 기능 비교
**쿼리(start_date=2026-01-01):**
- `tavily_search`: `spec-driven development AI agents 2026`
- `tavily_search`: `Claude Code plan mode architecture design 2026`
- `tavily_search`: `AI agent software architecture system design generation 2026`
- `tavily_search`: `GitHub spec kit spec-driven development 2026`
- `tavily_search`: `LLM requirements to technical design task breakdown 2026`
- `tavily_extract`: Claude Code plan mode 공식문서, spec-driven 가이드 본문
- `tavily_crawl`: 관련 docs 도메인(릴리스/가이드)
**신뢰도:** 도구기능=A, 성숙도 평가=B

### 🎯 D2 — 구현(코딩) 자동화 (Implement)  ★핵심
**slug:** `implementation-automation`
**목표:** LLM 도구가 설계로부터 **실제 코드를 자동 구현**하는 2026 역량 — 다파일/코드베이스 전체 수정, 에이전틱 코딩 루프.
**기준(5+):** ① 에이전틱 코딩 루프(스스로 읽기→수정→실행 반복) ② 다파일·코드베이스 전반 변경 능력 ③ 대형/레거시 코드베이스 대응 ④ 도구 호출·터미널 실행 자율성 ⑤ 구현 정확도·반복 수정 ⑥ 컨텍스트 한계 대응(긴 작업)
**쿼리:**
- `tavily_search`: `agentic coding loop autonomous implementation 2026`
- `tavily_search`: `Claude Code multi-file codebase-wide changes 2026`
- `tavily_search`: `AI coding agent large legacy codebase implementation 2026`
- `tavily_search`: `autonomous code generation whole feature project 2026`
- `tavily_extract`: 도구별 구현 역량 문서·기술 블로그·사례 본문
**신뢰도:** 역량=A/B, 사례=B

### 🎯 D3 — 테스트 자동화 · 자가검증 (Test & Verify)  ★핵심
**slug:** `test-automation-selfverify`
**목표:** LLM 도구가 **테스트를 자동 작성·실행하고, 스스로 통과 여부를 검증해 "개발 완료"를 판정**하는 2026 현황.
**기준(5+):** ① AI 테스트 자동 생성(단위·통합·E2E) ② TDD-with-agents(테스트 먼저) ③ 테스트–수정 자가 루프(self-healing) ④ "완료 판정"·수용 기준 자동 확인 ⑤ false-green(통과한 척) 등 테스트 신뢰성 함정 ⑥ CI 연계
**쿼리:**
- `tavily_search`: `AI agent automated test generation 2026`
- `tavily_search`: `TDD with AI agents test-driven development 2026`
- `tavily_search`: `AI coding agent self-verification test-fix loop 2026`
- `tavily_search`: `AI agent knows task complete acceptance criteria 2026`
- `tavily_search`: `AI generated tests false positive reliability 2026`
- `tavily_extract`: 테스트 자동화 사례·도구 문서 본문
**신뢰도:** 기능=A, 신뢰성 함정=B/C

### 🎯 D4 — LLM 코딩 도구 지형 (설계~테스트 역량 중심)  ★핵심
**slug:** `llm-coding-tools-landscape`
**목표:** Claude Code·Cursor·Codex·Copilot agent·Windsurf·Devin·Antigravity 등을 **"설계→구현→테스트 자동화 역량"** 기준으로 2026 비교.
**기준(5+):** ① 2026 신버전·메이저 업데이트 ② 설계 역량(plan/spec) ③ 구현 자율성 ④ 테스트·검증 통합 ⑤ 가격·사용량 ⑥ 포지셔닝·차별점
**쿼리:**
- `tavily_search`: `Claude Code Cursor Codex Copilot 2026 design implement test capabilities`
- `tavily_search`: `best LLM coding tool end-to-end 2026 comparison`
- `tavily_search`: `AI coding agent 2026 new release agentic` (news, days=120)
- `tavily_extract`: 각 도구 공식 2026 릴리스 노트/changelog
- `tavily_map`+`tavily_crawl`: 주요 도구 docs "whats-new"
**신뢰도:** 스펙=A, 채택=B/C

### 📊 Q1 — 정량 · 시계열 트렌드
**slug:** `quantitative-trends`
**목표:** "설계→테스트 자동화" 도구 수요가 2026 *증가 중*임을 정량 입증.
**기준(5+):** ① 시장규모·성장률 ② 개발자 도입률 설문 ③ 검색량 추세(Google Trends 인용) ④ 채용 시계열(Indeed/LinkedIn 2026) ⑤ 투자·펀딩 ⑥ GitHub 정량
**쿼리:**
- `tavily_search`: `AI coding tools market size 2026 forecast growth`
- `tavily_search`: `developer survey 2026 AI coding agent adoption percentage`
- `tavily_search`: `AI software development funding investment 2026`
- `tavily_extract`: Statista 무료, MarketsAndMarkets 2026 보도자료
- `tavily_search`: `Google Trends AI coding agents 2026`
**신뢰도:** 시장규모=B, 채용=A, 검색량=B

### 📊 Q2 — 벤치마크 · 평가
**slug:** `benchmarks-evaluation`
**목표:** 구현·테스트 자동화 성능을 객관 수치로 (SWE-bench Verified/Pro, Terminal-bench 등 2026).
**기준(5+):** ① 2026 주요 벤치 종류 ② 모델/에이전트별 점수 ③ 테스트 통과율(pass@k) ④ 벤치 한계·오염 논란 ⑤ 실업무↔점수 괴리 ⑥ 순위 변동
**쿼리:**
- `tavily_search`: `SWE-bench Verified 2026 leaderboard coding agent scores`
- `tavily_search`: `coding agent benchmark 2026 Terminal-bench results`
- `tavily_search`: `AI coding benchmark limitations contamination 2026`
- `tavily_extract`: 공식 리더보드/벤치 사이트 본문 (스니펫 추정 금지)
**신뢰도:** 점수=A(1차 extract 필수), 해석=B

### 🎯 P1 — 실무 워크플로우 · 베스트프랙티스  ★핵심(관점) — *Wave 2*
**slug:** `practitioner-workflow`
**입력:** D1~D4 결과 참조
**목표:** 실무 개발자가 2026년 **설계→코드→테스트 루프를 실제로 어떻게 굴리나** + 함정.
**기준(5+):** ① 검증된 루프 운영법(spec→plan→implement→test) ② 병렬 worktree 등 멀티에이전트 실무 ③ TDD-with-agents 실사용 ④ human-in-the-loop 체크포인트 위치 ⑤ 안티패턴·실패담 ⑥ 커뮤니티 정서(HN·Reddit 2026)
**쿼리:**
- `tavily_search`: `AI coding agent workflow best practices design to test 2026`
- `tavily_search`: `spec driven development plan mode developer experience 2026`
- `tavily_search`: `parallel git worktree AI agents workflow 2026`
- `tavily_search`: `human in the loop AI coding checkpoints anti-patterns 2026`
- `tavily_extract`: 실무자 심층 블로그(2026)·HN 토론 본문
**신뢰도:** 합의 프랙티스=B, 정서=C

### 📊 P2 — 생산성 / ROI 실증  — *Wave 2*
**slug:** `productivity-roi-evidence`
**입력:** D1~D4, Q1 참조
**목표:** 설계→테스트 자동화가 실제 생산성·ROI에 미친 효과를 **측정 데이터로** (긍정/부정 양면).
**기준(5+):** ① 측정 연구(DORA 2026·기업/학술 실험) ② 코드 품질·재작업률 ③ 비용 절감 vs 증가(리뷰·디버깅) ④ "AI 생산성 역설" 논쟁 ⑤ 팀·직무 변화 ⑥ 기업 ROI 사례
**쿼리:**
- `tavily_search`: `AI coding productivity study 2026 measured impact developers`
- `tavily_search`: `DORA report 2026 AI software delivery performance`
- `tavily_search`: `AI coding ROI enterprise case study 2026`
- `tavily_search`: `does AI make developers faster slower 2026 study`
- `tavily_extract`: 연구 원문·리포트 본문 (수치 직접 확인)
**신뢰도:** 측정연구=A, 사례=B, 역설=B/C

### 📊 P3 — 한계 · 실패모드 · 리스크  — *Wave 2*
**slug:** `limitations-failure-modes`
**입력:** D1~D4 참조
**목표:** 설계→구현→테스트 자동화가 **어디서 깨지나**를 집중 조사.
**기준(5+):** ① false-green/flaky 테스트(통과한 척) ② 환각·잘못된 구현 ③ 설계 드리프트(의도 이탈) ④ 보안 취약점 생성 ⑤ 유지보수성·기술부채 ⑥ 대형 코드베이스 한계
**쿼리:**
- `tavily_search`: `AI generated code maintainability security problems 2026`
- `tavily_search`: `AI generated tests false green flaky reliability 2026`
- `tavily_search`: `AI coding agent failure modes hallucination 2026`
- `tavily_search`: `AI code security vulnerabilities study 2026`
- `tavily_extract`: 보안/품질 연구·사례 본문
**신뢰도:** 보안연구=A, 실패담=B/C

### 🔻 X1 — 주변 맥락 (저비중, 압축)  — *Wave 2*
**slug:** `context-peripheral`
**목표:** 핵심 루프와의 **관계만** 가볍게: ① 앱빌더·바이브코딩 ② 멀티에이전트 오케스트레이션 ③ 배포·운영 연계.
**기준(3+):** ① 각 영역 2026 한 줄 동향 ② 핵심 설계→테스트 루프와의 접점 ③ 핵심 초점에서 제외한 이유 명확화
**쿼리(각 1~2개만):**
- `tavily_search`: `vibe coding app builder 2026 Lovable v0 Bolt`
- `tavily_search`: `multi-agent orchestration software development 2026`
- `tavily_search`: `AI automated deployment CD ops 2026`
**신뢰도:** B/C (맥락용, 깊이 낮음 명시)

---

## 4. Wave 3 — 종합 + 적대적 검증

### 메인 에이전트: 종합 리포트
- 10개 결과 통합 → `research/00-종합리포트-2026-06.md`
- 구성: 임원요약 → **핵심 루프(설계·구현·테스트) 심층** → 도구 지형 → 실무 워크플로우 → 효과·근거(생산성/ROI/벤치) → 한계·리스크 → 주변 맥락(요약) → 2026 핵심 트렌드 N개 → 결론(강도 명시)
- 서브 결과를 그대로 신뢰하지 않음: 등급·출처유효성·A/B/C 일관성 점검.

### 🕵️ V1 — 적대적 검증 서브 에이전트
**slug:** `adversarial-verification`
**목표:** ① **2026 시점필터 준수 감사**(발행일 재확인, 2025 잠입 적발) ② 출처 실재성 재검색 ③ 핵심 주장 3표 적대적 검증(2/3 반증 시 폐기) ④ 과장 적발(통설 범위) ⑤ 비판 등급화(확정/잠정/가설).
**출력:** `research/01-검증리포트-2026-06.md`

---

## 5. 산출물 구조

```
topics/ai-auto-project-dev-2026/
├── research-plan-2026-06.md
└── research/
    ├── design-automation-2026-06.md            (🎯D1)
    ├── implementation-automation-2026-06.md     (🎯D2)
    ├── test-automation-selfverify-2026-06.md    (🎯D3)
    ├── llm-coding-tools-landscape-2026-06.md    (🎯D4)
    ├── quantitative-trends-2026-06.md           (📊Q1)
    ├── benchmarks-evaluation-2026-06.md         (📊Q2)
    ├── practitioner-workflow-2026-06.md         (🎯P1)
    ├── productivity-roi-evidence-2026-06.md     (📊P2)
    ├── limitations-failure-modes-2026-06.md     (📊P3)
    ├── context-peripheral-2026-06.md            (🔻X1)
    ├── 00-종합리포트-2026-06.md                  (메인)
    └── 01-검증리포트-2026-06.md                  (🕵️V1)
+ .serena/memories/aapd-*-2026-06.md
```

---

## 6. 서브 에이전트 프롬프트 표준 (6요소)
① 조사대상·slug ② 평가기준 5+ ③ tavily 최소 호출수(search≥6, extract≥3; 핵심 D1~D4·P1은 extract≥4) ④ 출력 파일경로+형식 ⑤ A/B/C 등급 의무 ⑥ "리서치 신뢰성 10규칙 + 🔴2026 시점필터" 준수 명시.

---

## 7. 실행 TODO 체크리스트

- [ ] **P0** 플랜(v2) 사용자 승인
- [ ] **P1** Wave 1 — 6개 병렬 디스패치 (🎯D1·D2·D3·D4 + 📊Q1·Q2)
- [ ] **P1** Wave 1 결과 6종 검증
- [ ] **P2** Wave 2 — 4개 병렬 디스패치 (🎯P1 + 📊P2·P3 + 🔻X1)
- [ ] **P2** Wave 2 결과 4종 검증
- [ ] **P3** 메인 종합 리포트(00) 작성
- [ ] **P3** V1 적대적 검증(01) 디스패치
- [ ] **P4** 검증 반영 → 종합 확정(결론 강도) + 완료 보고
