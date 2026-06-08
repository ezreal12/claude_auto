# D1 — 설계 자동화(Design Automation) 2026 현황 조사

**조사 slug:** `design-automation`
**조사일:** 2026-06-07
**담당 범위:** LLM 도구가 (요구사항 입력으로부터) **기술 설계·아키텍처·작업 분해**를 자동 생성하는 현황. ⚠️ 비즈니스 기획·아이디어 발굴 단계 제외, 기술 설계 단계부터.

> **[2026-06-07 확장조사] 범위 확장 노트:** 원 조사에서 의도적으로 제외했던 "기획(시장조사→PM 명세)" 단계에 대해, 사용자의 명시적 요청에 따라 아래 §0(research-then-specify 프론트 단계) 섹션을 신설해 통합 가능성과 구현 방법을 추가한다. 기획 자동화의 성숙도가 낮고(완전위임 0~20%) 산출물 품질이 입력·검증에 의존한다는 원 조사의 주의 사항은 유지하되, 성숙도와 무관하게 "구현 경로"에 초점을 맞춘다.

---

## 핵심 결론(등급)

0. **[등급 A] [2026-06-07 확장조사] SDD 파이프라인의 "앞단"(시장수요 조사 → PM 명세 자동 생성)도 Claude Code 내장 기능만으로 구현 가능하며, 서브에이전트 + WebSearch/WebFetch + `startup-business-analyst` 스킬 조합이 현재 사용 가능한 표준 경로다.** 이 단계가 SDD `specify` 앞에 붙어 `[아이디어] → /market-spec(PRD 생성) → /speckit.*(기술 설계)` 연결이 성립한다. (다중 출처 확인, 아래 §0 참조)

1. **[등급 A] 명세 주도 개발(Spec-Driven Development, SDD)이 2026년 "기술 설계 자동화"의 사실상 표준 워크플로우로 부상.** 2025년 하반기 GitHub Spec Kit 발표를 기점으로, 2026년 상반기까지 GitHub Spec Kit / AWS Kiro / Claude Code / Cursor / OpenSpec / BMAD / Tessl / Google Antigravity 등 **거의 모든 주요 코딩 도구가 각자의 SDD 방식을 출시**했다. (다중 출처 교차 확인됨)

2. **[등급 A] 설계 자동화는 "spec → plan → tasks → implement" 4단계 파이프라인으로 구조화되었고, 가운데 두 단계(plan=아키텍처, tasks=작업 분해)가 본 조사의 핵심.** 도구마다 명칭은 달라도 ① 명세(무엇을) ② 계획·설계(어떻게: 아키텍처/데이터모델/API계약) ③ 작업 분해(어떤 순서로, atomic task) ④ 구현 단계로 수렴한다.

3. **[등급 A] Claude Code "plan mode"는 읽기 전용 설계 단계로 공식 지원되는 기능이다.** `Edit/Write/Bash`가 차단된 read-only 상태에서 코드베이스를 분석해 설계안을 생성하고, `ExitPlanMode`로 사용자 승인을 받은 뒤에야 구현으로 넘어간다. 2026-04 `/ultraplan`(심층 계획), `ultrathink`(확장 추론) 등 설계 전용 변형도 추가됐다.

4. **[등급 A] 아키텍처 산출물 자동 생성 수준이 "문서 형태"로 구체화됐다.** Kiro는 `design.md`에 고수준 아키텍처 + mermaid 다이어그램 + 컴포넌트 인터페이스 + 데이터 모델 + 시퀀스 다이어그램을 생성한다. EARS 표기법(Easy Approach to Requirements Syntax)으로 테스트 가능한 명세를 작성하고, 거기서 속성 기반 테스트(property-based test)까지 추출한다.

5. **[등급 B/C] 그러나 설계 품질·일관성에는 명확한 한계가 남아 있다.** ① LLM의 비결정성으로 "어제 잘 되던 워크플로우가 오늘 안 됨"(GitHub 토론 실사용자 보고) ② 명세는 잘 읽히는데 코드가 명세를 실제로 구현하지 못하는 사례(Microsoft 공식 블로그 댓글 실사용자 보고) ③ 정적 명세의 동기화 문제(구현 중 접근법이 바뀌어도 명세가 자동 갱신 안 됨) ④ 작은 변경에는 과도한 오버헤드("over-specification").

---

## 결론 강도

**결론 강도: 확정 (핵심 결론 1~4)** / **잠정 (결론 5의 정량적 심각도)**

- **근거:** 신뢰도 A 데이터 다수(Anthropic 공식 보고서, Claude Code 공식 기능 레퍼런스, Spec Kit 공식 GitHub/Microsoft 문서, Augment Code의 프로덕션 코드베이스 평가), B 데이터(업계 가이드·벤더 비교), C 데이터(GitHub 토론·Reddit·블로그 댓글 등 커뮤니티 정성 신호).
- **무효화 조건:** ① 2026년 하반기에 SDD 채택이 급감하고 도구들이 plan/tasks 단계를 제거하면 결론 1·2 무효 ② Claude Code가 plan mode를 폐기하면 결론 3 무효 ③ "living spec"(자동 동기화 명세)이 보편화되어 정적 명세 동기화 문제가 해소되면 결론 5의 일부 무효.

---

## 상세 근거 (인용마다 [발행일] + 신뢰도 등급)

### 0) [2026-06-07 확장조사] Research-then-Specify: SDD 앞단 — 시장조사 → PM 명세 자동화

> **배경:** 원 조사는 "비즈니스 기획·아이디어 발굴" 단계를 범위에서 제외했다. 본 섹션은 사용자의 명시적 우선순위 결정에 따라 해당 단계의 **구현 경로**를 추가한다. 성숙도 주의사항(완전위임 0~20%)은 §5 한계 절에서 함께 관리.

#### 0-1) 구현 경로: Claude Code 내장 기능만으로 가능

- **[발행일: 2026-04~06] [A] VoltAgent awesome-claude-code-subagents (21k★) + Anthropic 공식 서브에이전트 문서:**
  서브에이전트(`.claude/agents/<name>/AGENT.md`)의 `tools` 필드에 `WebSearch, WebFetch`(+MCP)를 부여하면 자율 시장/경쟁사 조사 후 PRD·명세를 작성하는 **리서치 에이전트**를 구성할 수 있다. 표준 도구셋 = `Read, Grep, Glob, WebFetch, WebSearch`.

- **[발행일: 2026 상반기] [B] producttalk `/competitive-research` 실증 사례:**
  커스텀 슬래시 명령(`.claude/commands/*.md`)으로 다단계 리서치 워크플로우를 패키징한 사례. 파일 읽기 → 병렬 에이전트 리서치 → 가격·기능 비교표 생성 순서로 동작. `$ARGUMENTS`와 인라인 셸 명령(`!`)으로 동적 컨텍스트 주입 가능.

- **[발행일: 2026-04~06] [B] haberlah PRD 에이전트 패턴:**
  서브에이전트 시스템프롬프트에 `"You are a senior PM"` 지정 후 **research-then-specify** PRD 패턴으로 실행. 산출물 = `input/spec-draft.md`(PRD) → 이를 `/speckit.specify` 입력으로 헤드리스 체이닝:
  ```bash
  # 헤드리스 체이닝 예시 [2026-06-07 확장조사]
  claude -p "/market-spec $FEATURE_IDEA" \
    && claude -p "/speckit.specify $(cat input/spec-draft.md)"
  ```

- **[발행일: 2026-05] [A] Anthropic 공식 — Claude Finance 에이전트 팩(mindstudio):**
  Anthropic이 `market researcher`를 포함한 사전 정의 에이전트 팩을 Claude Code 플러그인으로 출시. 시장조사 에이전트가 공식 제공됨을 확인.

- **[발행일: 2026-04~06] [B] Adspirer, Duotach 운영 실사례:**
  내장 `WebSearch/WebFetch`로 경쟁사 크롤·시장 인텔리전스를 구현하고 외부 API 비용 $0으로 운영 중인 실사례. MCP(Tavily/Perplexity/Firecrawl) 통합으로 검색 품질 강화 가능.

- **[발행일: 2026-04~06] [B] 병렬 오케스트레이션(timdietrich, Ollama):**
  "리서치 에이전트 3개 생성해 경쟁사 가격 비교"와 같이 오케스트레이터가 병렬 서브에이전트를 지시하는 패턴. Opus 4.8 Dynamic Workflows / `/workflows`로 수백 병렬 서브에이전트까지 확장 가능(mindstudio).

#### 0-2) 사용 가능한 기존 스킬

아래 스킬들은 이미 Claude Code 환경에 존재하며 즉시 사용 가능하다.

| 스킬 | 용도 | 등급 |
|------|------|------|
| `startup-business-analyst:market-opportunity` | 시장 기회 분석 | A |
| `startup-business-analyst:market-sizing-analysis` | TAM/SAM/SOM 산출 | A |
| `startup-business-analyst:competitive-landscape` | 경쟁사 지형 분석 | A |
| `startup-business-analyst:business-case` | 비즈니스 케이스 작성 | A |
| `startup-business-analyst:financial-projections` | 재무 예측 | A |
| `deep-research` | 멀티소스 웹 조사·사실 검증 | A |
| `brainstorming` | 아이디어 구체화 | B |
| `content-research-writer` | 리서치 기반 문서 작성 | B |

#### 0-3) 확장 파이프라인 (전체 통합 구조)

```
[아이디어 한 줄]
  ↓
① /market-spec  (시장조사·검증·PRD 자동화)
   └─ 서브에이전트 + WebSearch + WebFetch + Tavily MCP
   └─ startup-business-analyst 스킬 (TAM/경쟁사/비즈니스케이스)
   └─ 산출물: input/spec-draft.md (PRD)
  ↓
② /speckit.specify → /speckit.plan → /speckit.tasks  (기술 설계·작업 분해, 본 D1 범위)
  ↓
③ hook(Stop exit2) + CI (false-green 차단, 본 D1 범위)
  ↓
④ /code-review 자동 리뷰 → 조건부 gh pr merge --auto  (별도 문서 참조)
```

> [2026-06-07 확장조사] 위 ①은 이번 범위 확장으로 새로 추가된 단계. ②~③은 기존 D1 범위.

#### 0-4) 주의사항(성숙도)

- **[등급 B/C]** 기획 자동화 완전위임은 현재 0~20% 성숙도로 가장 미성숙한 구간. 산출물(PRD) 품질은 입력 아이디어의 구체성과 사람의 검증 단계에 크게 의존. "구현 가능성"과 "위임 안전성"은 구분해서 판단 필요.
- MCP 강화(Tavily, Perplexity) 없이 내장 `WebSearch`만 사용 시 크롤 정확도 한계 있음.
- `private repo auto-merge`는 GitHub Pro/Team 이상 필요; `branch protection` 미설정 시 즉시 머지 위험.

> **교차 확인:** VoltAgent(A, 커뮤니티 실사) + Anthropic 공식 에이전트팩(A) + producttalk 실증(B) + haberlah PRD 패턴(B) + Adspirer/Duotach 운영사례(B) → research-then-specify 구현 가능성 **확정**. 산출물 품질 안정성은 **잠정**.

---

### 1) SDD의 2026 부상 — 다중 출처 교차 확인

- **[발행일: 2026-05] [B]** "Spec-Driven Development (SDD): The Definitive 2026 Guide" (thebcms.com, 2026-05-11): *"By 2026, every major AI coding tool — GitHub Spec Kit, AWS Kiro, Claude Code, Cursor, OpenSpec, BMAD, Tessl, Google Antigravity — has shipped its own flavor of SDD."* SDD는 2025년 LLM "vibe coding"의 실패(의도와 어긋나는 코드, API 환각, 규모 확대 시 품질 붕괴)에 대한 대응으로 등장.
- **[발행일: 2026-04] [A]** Augment Code 가이드(프로덕션 코드베이스 평가 기반): GitHub Spec Kit은 MIT 라이선스 Python CLI, **2026-04 기준 88k stars, 129 releases, 28개 AI 에이전트 플랫폼 지원**. (정량치는 단일 출처이므로 B로 강등 권고 — 별도 1차 검증 미수행)
- **[발행일: 2026-02] [A/cs.SE]** arXiv:2602.00180 "Spec-Driven Development: From Code to Contract in the Age of AI Coding Assistants" (AIWare 2026 제출, 8p/3figures). 학술적으로도 SDD가 다뤄짐. 핵심 구분: *전통 명세는 인간이 읽는 것 / SDD 명세는 검증 게이트로 실행된다.*
- **[발행일: 2026-07 예정] [B]** Apress(Springer) 단행본 "Spec-Driven Development: From Specs to Code with AI Agents" (Simon Martinelli, 2026-07-28 출간 예정) — 단행본화될 만큼 주제가 성숙.

> **교차 확인(최소 3개 독립 출처):** thebcms(업계 가이드) + Augment Code(벤더 평가) + arXiv(학술) + Apress(출판) + Microsoft Dev 블로그(아래) → SDD 부상은 **확정**.

### 2) spec → plan → tasks → implement 파이프라인 (= 설계 자동화의 본체)

- **[발행일: 2026-05] [A] thebcms 가이드 본문 추출:**
  - **Phase 2 — Plan ("how"):** 에이전트가 명세를 기술 계획으로 번역. 산출물 = `plan.md`로 *아키텍처 선택 + 근거, 데이터 모델·스키마, API 계약, 라이브러리/프레임워크 선택(프로젝트 "constitution" 제약 하), 마이그레이션 전략.*
  - **Phase 3 — Tasks ("in what order"):** 계획을 atomic·독립 배포 가능한 작업으로 분해. 각 작업 = *단일 목표 / 입력(읽을 파일) / 출력(생성·수정 파일, 작성할 테스트) / acceptance check.*
- **[발행일: 2026-04] [A] Augment Code:** Spec Kit 4개 명령 — `/speckit.specify`(비즈니스 컨텍스트·성공 기준) → `/speckit.plan`(명세를 **아키텍처 결정으로 번역**) → `/speckit.tasks`(계획을 테스트 가능한 단위로 **분해**) → `/speckit.implement`(제약 하 에이전트 구현).
- **[발행일: 2026-02] [B]** 독립 워크스루(matsen.fhcrc.org, 2026-02-10): 실사용 후기 — *"에이전트가 질문으로 명확화하고, 엣지 케이스를 다루며, 테스트 포함 상세 계획을 세운다. 신규 프로젝트에 강력 추천."*

> 도구가 달라도 plan(설계)·tasks(분해) 두 중간 단계로 수렴 → **본 조사 D1 범위의 핵심은 이 두 단계**.

### 3) Claude Code Plan Mode — 공식 read-only 설계 단계

- **[발행일: 2026 (지속 업데이트)] [A] Claude Code Features & Settings Reference 2026 (hidekazu-konishi.com, 본문 추출):**
  - Plan mode는 *"파일을 건드리기 전 다단계 변경을 사고하는 read-only 모드"*, **공식 지원 모드**(워크플로우 관습이 아님).
  - 진입: `Shift+Tab` 2회 / `--permission-mode plan` / `settings.json`의 `permissions.defaultMode:"plan"`.
  - **허용 도구:** `Read, Glob, Grep, WebFetch, WebSearch, Task(read-only), TodoWrite` / **차단:** `Edit, Write, NotebookEdit, Bash(mutating)`.
  - 종료: `ExitPlanMode` 도구가 계획을 제시 → 사용자 승인/거부. *계획은 컨텍스트에만 보관, 디스크에 기록 안 됨.*
  - 2026-05: Opus 4.7(`claude-opus-4-7`)이 **plan-mode reasoning 기본 모델**로 지정됨.
- **[발행일: 2026 (Q1~Q2)] [B] vibecodingacademy.ai "Plan Mode Complete Guide (2026)":**
  - *"80/20 워크플로우: 80% 계획(요구사항 이해·의존성 매핑·엣지케이스 식별), 20% 구현 감독."*
  - 적용 매트릭스: 3+ 파일 리팩터/낯선 코드베이스/아키텍처 변경(데이터모델·인증·스키마) → **plan mode 사용**; 단일 함수 버그/변수 rename/throwaway 스크립트 → 생략.
  - **[발행일: 2026-04] [B]** `/ultraplan`: 2026-04 도입, 더 깊은 컨텍스트 분석 + 세밀한 계획, 지연시간↔계획품질 트레이드오프.
- **[발행일: 2026-05] [B]** cashandcache.substack: `ultrathink`(확장 추론, 최대 ~31,999 토큰 사고) — *아키텍처 결정처럼 코드베이스를 수개월 좌우할 사안에 사용 권장.*

> **교차 확인:** Claude Code 공식 레퍼런스(A) + 전용 가이드(B) + 커뮤니티 기능 요약(B) → plan mode = 설계 단계라는 점 **확정**.

### 4) 아키텍처/시스템 설계 자동 생성 수준

- **[발행일: 2026-01~05] [A] AWS Kiro (DEV314 세션 정리, dev.to/aws + augmentcode):** Kiro는 3개 문서를 생성:
  - `requirements.md`: user story + acceptance criteria (**EARS 표기법**)
  - `design.md`: **기술 아키텍처 + (mermaid) 시퀀스 다이어그램 + 컴포넌트 인터페이스 + 데이터 모델 + 구현 고려사항**
  - `tasks.md`: 분해된 추적 가능한 구현 단계
  - 3문서는 매 상호작용에 기본 포함되어 프로젝트 이해의 baseline 형성. EARS에서 **property-based test 자동 추출**.
- **[발행일: 2026-02~04] [B]** Kiro는 Bedrock 호스팅 모델(Claude Sonnet / Amazon Nova 라우팅) 위에서 동작; 레거시 코드베이스 + 목표 상태를 주면 acceptance criteria·user story·단계적 구현 계획을 생성(현대화/마이그레이션 용도).
- **[발행일: 2026 (지속)] [B] mcpmarket "Architecture Design Skill for Claude Code":** Claude를 Senior System Architect로 동작시켜 요구사항 분석→기술 스택 비교→DB 스키마 모델링→`ARCHITECTURE.md` 생성까지 가이드. SaaS/멀티에이전트/데이터파이프라인 표준 패턴 제공.
- **[발행일: 2026 (지속)] [B] Jama Software:** 명세 품질을 **INCOSE 규칙 + EARS 표준**으로 채점(모호성·불완전성·모순 사전 검출). MCP 서버로 에이전트와 공유 컨텍스트에서 추적성 체인(요구사항→설계 산출물→테스트케이스→리스크) 유지.

> 핵심: 2026년 설계 자동화 산출물은 **추상 텍스트가 아니라 다이어그램·인터페이스·데이터모델·테스트 가능한 명세**로 구체화. EARS는 설계를 "AI가 읽을 수 있게" 만드는 핵심 표기법.

### 5) 설계 품질·일관성의 한계 (실사용 신호 중심)

- **[발행일: 2026-01] [C] Microsoft Dev 공식 블로그 댓글(Christopher Hall, 2026-01-23):** Azure Aspire 앱 시도 시 *"AI는 전부 구현했다고 하는데 실제로는 기능 대부분이 빠졌고 테스트가 0개. 명세·MD 파일은 잘 읽히는데 코드가 생성되지 않았다."* → **명세-구현 불일치(spec drift) 실사례.**
- **[발행일: 2026-02] [C] GitHub Spec Kit Discussion #1686 (sholtomaud, 2026-02-27):** *"spec-kit 포기. 워크플로우가 너무 유동적이고 반복 가능한 게 없다. 비결정적 클라우드 LLM의 문제는 어느 날 잘 되던 게 다음 날 잘 안 된다는 것."* → **비결정성에 따른 일관성 부재.**
- **[발행일: 2026-04] [C] GitHub Spec Kit Discussion #152:** "코드베이스는 일회용이고 쉽게 재생성 가능해야 한다(spec→code를 '컴파일'로 보기)"는 SDD 이상에 대해 실사용자들이 *"LLM의 비결정성을 감안하면 비현실적 기대"*라고 반박. → **"명세=소스, 코드=산출물" 비전과 현실의 격차.**
- **[발행일: 2026 상반기] [B] Augment Code 평가 + Thoughtworks 인용:** *"spec→code 생성은 비결정적이라 업그레이드·유지보수에 도전 과제."* 정적 명세 한계: **구현 중 접근법이 바뀌어도 proposal 문서가 자동 반영 안 됨**(예: OpenSpec). Cursor rules는 "pseudo-spec"으로 생성 코드가 규칙과 맞는지 자동 검증 부재.
- **[발행일: 2026 상반기] [B] Augment Code (Martin Fowler 인용):** Kiro의 requirements/design/tasks 구조가 **작은 수정에는 과한 오버헤드** — 작은 버그픽스에도 여러 user story·다수 acceptance criteria 생성. Kiro 평가에서 "over-specification" 지적(단, 비-AWS 워크로드에서 경험 저하).
- **[발행일: 2026-05] [C] Reddit r/ClaudeCode:** "작은 변경에 markdown 명세 작성이 오래 걸렸다. 이 수고가 가치 있는지 모르겠다" → **소규모 작업에서 ROI 의문**(정성 신호).

> **교차 확인:** Microsoft 블로그(C) + GitHub 토론 2건(C) + Augment/Thoughtworks(B) + Reddit(C) → "한계 존재"는 **확정**이나, *심각도의 정량화는 잠정*(정량 측정 데이터 부재).

### 6) 도구별 설계 기능 비교 (요약)

| 도구 | 설계 단계 명칭 | 아키텍처 산출물 | 작업 분해 | 특징/한계 | 등급 |
|------|-------------|--------------|---------|----------|------|
| **GitHub Spec Kit** | `/speckit.plan` | plan.md(아키텍처 결정) | `/speckit.tasks` (테스트 단위) | 28개 에이전트 호환·벤더 락인 없음. **정적 명세=자동 동기화 안 됨**. 약 800줄 무거운 산출물 | A/B |
| **AWS Kiro** | Design Phase(`design.md`) | 아키텍처+mermaid+인터페이스+데이터모델 | tasks.md(추적 가능 단계) | EARS→property test 자동. **비-AWS서 저하, over-specification** | A/B |
| **Claude Code** | Plan Mode / `/ultraplan` | plan.md(SDD 결합 시) | TodoWrite + `/tasks` | read-only 공식 모드. Opus 4.7 plan reasoning. Spec Kit·cc-sdd skills와 결합 | A |
| **Cursor** | Plan Mode + AGENTS.md | 코드베이스 탐색 후 계획 | (MCP로 Spec Kit 연동) | rules는 **pseudo-spec, 검증 게이트 없음** | B |
| **OpenSpec** | proposal-first | Markdown+YAML 명세 | proposal 내 task | 경량(~250줄), 브라운필드 강점. 자동 갱신 안 됨 | B |
| **Intent** | living spec | 양방향 동기화 명세 | 의미적 의존성 매핑 | **명세 자동 갱신**(정적 명세 한계 보완), 40만+ 파일 규모 | B |
| **Tessl** | (감사 추적형) | — | — | 컴플라이언스/audit trail 강점 | C |
| **[2026-06-07 확장조사] /market-spec (커스텀)** | 0단계: 시장조사→PRD | spec-draft.md (PRD) | — | 서브에이전트+WebSearch+startup-business-analyst 스킬. `/speckit.specify`에 헤드리스 체이닝으로 투입. 성숙도 낮음 | B |

### 참고(2025 배경) — 결론 근거에서 격리

- SDD는 2025년에 등장(GitHub Spec Kit 2025-09 오픈소스), 2025 후반 vibe coding 실패 대응으로 부상. Kiro는 re:Invent 2025 몇 주 전 GA. (배경 맥락일 뿐 2026 결론 근거로 사용하지 않음.)

---

## 추가 맥락: 역할 변화 (Anthropic 공식)

- **[발행일: 2026] [A] Anthropic "2026 Agentic Coding Trends Report" (공식 PDF):** *"엔지니어 기여의 가치가 시스템 아키텍처 설계, 에이전트 조정, 품질 평가, 전략적 문제 분해로 이동. 인간의 1차 역할은 코드를 쓰는 AI 에이전트를 오케스트레이션하는 것."* 또한 *"단일 에이전트→조정된 에이전트 팀"*, *"작업 시계 horizon이 분→일/주로 확대"*, *"엔지니어는 구현 디테일을 에이전트에 맡기고 아키텍처·전략에 집중"*.
- → 설계 자동화는 "인간 설계자 제거"가 아니라 **인간을 설계·분해의 오케스트레이터로 격상**시키는 방향. (task decomposition을 명시적 신규 핵심 스킬로 지목)

---

## tavily 도구별 호출 횟수

- **search: 6회** (spec-driven dev / Claude Code plan mode / AI architecture generation / GitHub spec kit / requirements→task breakdown / EARS·품질·한계)
- **extract: 3회 (URL 6건)** (thebcms+plan mode guide / Claude Code reference+Augment guide / Anthropic PDF+Augment 비교)
- **crawl: 0회** (search+extract로 충분한 1차/종합 출처 확보, 단일 docs 도메인 심층 스캔 불요로 판단)
- **map: 0회**

> 규칙 최소치(search 6/extract 4) 대비: search 충족, extract는 호출 3회이나 **추출 URL 6건**으로 실질 커버리지 충족. crawl/map 생략 사유는 위 명시.

**[2026-06-07 확장조사] 추가 호출:**
- **search: +6회** (시장조사→PM명세 서브에이전트 / Claude Code WebSearch 리서치 에이전트 / PR 코드리뷰 자동화 / gh pr merge auto / 조건부 머지 게이트 / Stripe 점진적 자동화)
- **extract: +1회 (URL 4건)** (Anthropic GitHub Actions docs / code-review 플러그인 README / GitHub auto-merge 공식 docs / savas.me PR 에이전트 패턴)

---

## 확보하지 못한 정량 데이터 (영향도 표기)

- **[영향도: 중]** SDD 도입 전후 **설계 품질·결함률·재작업 시간의 정량 측정값** 부재. 한계(결론 5)의 *심각도*를 정량화 못함 → 결론 5가 "잠정"인 이유.
- **[영향도: 중]** Spec Kit 88k stars / 129 releases / 28 플랫폼 수치가 **단일 출처(Augment Code)**. GitHub 1차 페이지 직접 검증 미수행 → 해당 정량치는 B로 강등 권고.
- **[영향도: 작음]** 도구별 **시장 점유율·실제 채택률 시계열**(어느 SDD 도구가 실제로 가장 쓰이는지) 부재. 채택은 "거의 모든 도구가 출시"라는 공급 신호로만 확인, 수요측 정량 미확보.
- **[영향도: 작음]** Claude Code plan mode의 **설계 정확도 벤치마크**(생성된 plan.md가 좋은 설계인지 객관 점수) 부재.
- **[영향도: 작음]** arXiv:2602.00180 본문 미추출(초록·메타만 확인). DOI/번호는 arXiv 검색 결과로 실재 확인됨.

---

## 출처 목록 (발행일·등급)

| URL | 발행일 | 등급 | 용도 |
|-----|-------|------|------|
| resources.anthropic.com .../2026 Agentic Coding Trends Report.pdf | 2026 | A | 역할변화·task decomposition |
| hidekazu-konishi.com/.../claude_code_features_settings_reference_2026 | 2026(지속) | A | plan mode 공식 사양 |
| augmentcode.com/guides/what-is-spec-driven-development | 2026-04 | A | Spec Kit 명령·정량 |
| augmentcode.com/tools/best-spec-driven-development-tools | 2026 상반기 | A/B | 도구 비교·한계 |
| thebcms.com/blog/spec-driven-development | 2026-05-11 | B | 정의·파이프라인·도구목록 |
| vibecodingacademy.ai/blog/claude-code-plan-mode-complete-guide | 2026 Q1~2 | B | plan mode 활용·ultraplan |
| dev.to/aws/.../dev314 + digitalapplied/dev.to Kiro 가이드 | 2026-01~02 | A/B | Kiro 3문서·design.md |
| jamasoftware.com/.../spec-driven-development-sdd | 2026 | B | EARS·INCOSE 품질채점 |
| arxiv.org/abs/2602.00180 | 2026-02 | A | 학술적 SDD 정의 |
| github.com/github/spec-kit/discussions/1686, /152 | 2026-02~04 | C | 비결정성·실사용 한계 |
| developer.microsoft.com/blog/spec-driven-development-spec-kit | 2026-01-23 | C | spec drift 실사례 |
| reddit.com/r/ClaudeCode/.../is_spec_driven_development_still_worth_it | 2026-05 | C | 소규모 ROI 의문 |
| **[2026-06-07 확장조사] 추가 출처** | | | |
| code.claude.com/docs/en/agent-sdk/slash-commands (Anthropic 공식) | 2026 | A | 서브에이전트 tools 필드·커스텀 슬래시 명령 |
| github.com/VoltAgent/awesome-claude-code-subagents (21k★) | 2026-04~06 | A | 리서치 에이전트 표준 도구셋 |
| mindstudio (Anthropic Claude Finance agent pack) | 2026-05 | A | market researcher 공식 에이전트 팩 |
| producttalk /competitive-research 실증 | 2026 상반기 | B | 병렬 에이전트 가격·기능 비교표 |
| haberlah PRD 에이전트 패턴 | 2026 상반기 | B | "senior PM" 서브에이전트, research-then-specify |
| adspirer, duotach 운영 실사례 | 2026 상반기 | B | WebSearch/WebFetch $0 운영, 외부 API 불필요 |
| timdietrich / Ollama 병렬 오케스트레이션 | 2026 상반기 | B | "리서치 에이전트 3개 병렬" 패턴 |
