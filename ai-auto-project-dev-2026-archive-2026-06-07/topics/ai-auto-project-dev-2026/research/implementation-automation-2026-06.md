# D2 — 구현(코딩) 자동화 (Implementation Automation) 조사 (2026-06)

조사일: 2026-06-07 | 담당 slug: `implementation-automation` | 전체 플랜: `topics/ai-auto-project-dev-2026/research-plan-2026-06.md`

---

## 핵심 결론(등급)

**결론 강도: 잠정(증거 강함, 일부 영역 확정)**

1. **에이전틱 코딩 루프(읽기→수정→실행→실패읽기→자가수정)는 2026년 모든 주요 도구의 기본 동작**으로 확립됨 — Claude Code, OpenAI Codex, Cursor Composer, GitHub Copilot Agent, Gemini CLI 전부 터미널/도구 실행 자율성 보유. **[A]**
2. **다파일·코드베이스 전반 변경은 성숙 단계.** 단순한 단일파일 수정을 넘어, 함수 rename을 50개 파일의 호출부·import·테스트·문서까지 동시 전파하는 수준이 표준 기능. **[A]**
3. **그러나 "벤치마크 성공률"과 "실제 머지 가능성" 사이에 큰 갭 존재.** SWE-bench Verified(단일파일 중심)는 ~80-89%지만, 다파일·실무 난이도의 **SWE-bench Pro에서는 최상위 모델도 45.9~69.2%로 급락**(같은 모델이 -19~35pp 하락). **[A]**
4. **대형/레거시 코드베이스 대응은 실증 사례로 입증됨** — Rakuten이 Claude Code로 vLLM(1,250만 LOC)에 활성화 벡터 추출 메서드를 **7시간 단일 실행으로 자율 구현, 99.9% 수치 정확도**. 단 이는 *잘 정의된 스펙* 작업. **[A: Anthropic 1차 보고서]**
5. **긴 작업(컨텍스트 한계) 대응이 2026 최대 미해결 과제.** "컨텍스트 한계·컨텍스트 rot·정렬 드리프트"의 3대 벽 → 체크포인트/재개, 외부 상태 레이어, 서브에이전트 오케스트레이션으로 우회 중. 그리고 **자율 생성 코드는 지속적 기술부채(정적분석 경고 +18%, 인지복잡도 +39%)를 유발**. **[A/B]**

---

## 상세 근거 ([발행일] + A/B/C)

### ① 에이전틱 코딩 루프 — 표준화됨 [A]

- **kilo.ai "Beyond Autocomplete"** [발행일: 2026, 정확월 불명→C로 강등하나 내용은 다출처 교차로 보강]: "2026 기본 워크플로 = 하이브리드: IDE에서 계획 → 에이전트가 샌드박스에서 로컬 실행 → CI+PR 리뷰 후 머지". 단일 실행 루프에서 "에이전트가 테스트 실행, 실패 읽기, 코드 수정"을 네이티브 지원하는 플랫폼: **KiloCode, Claude Code(terminal-native), Codex(`--full-auto` 샌드박스), Cursor(Composer + 터미널 통합)**. [B]
- **Dave Patten "State of AI Coding Agents 2026"** [발행일: 2026-03-12, Medium=B]: 2026 핵심 전환 = 장기 실행 워크플로. 표준 루프 6단계 = "작업 분석 → 저장소 탐색 → 변경 구현 → 테스트 실행 → 실패 디버그 → 반복". [B]
- **arXiv 2604.02547 "Behavioral Drivers of Coding Agent Success and Failure"** [발행일: 2026, arXiv=A]: 성공/실패를 가르는 것은 *궤적 구조* — "편집 전에 컨텍스트를 수집하고 더 많이 검증하는 에이전트가 일관되게 성공". 즉 read→validate→edit 루프 품질이 결과를 결정. [A]

### ② 다파일·코드베이스 전반 변경 [A]

- **Milvus "How does Claude Code handle multi-file edits"** [발행일: 2026, B]: "함수가 50개 파일에서 쓰이면 모든 호출부·import·테스트·문서를 동시 업데이트하며 충돌 검사". 대형 리팩터는 배치 분할(50파일 편집→테스트 검증→다음 배치). [B]
- **nxcode.io "Claude AI 2026 Guide"** [발행일: 2026, B]: 풀 코드베이스 인식(import 체인·아키텍처 패턴 이해), 데이터 모델 리팩터 시 컨트롤러·테스트·마이그레이션·문서 전부 갱신. [B]
- **SitePoint "AI Coding Tools 2026"** [발행일: 2026, B] 비교표: Agentic Multi-file Editing은 Claude Code/Cursor/Copilot **모두 "Full"**. 단 Codebase-wide Context는 Claude Code/Cursor "Full" vs Copilot "Partial". 매우 큰 저장소(10만+ 파일, 100만+ LOC)에서는 "Copilot의 풀-코드베이스 추론이 Claude Code/Cursor에 여전히 뒤처짐". [B]

### ③ 대형/레거시 코드베이스 대응 [A/B]

- **Anthropic "2026 Agentic Coding Trends Report"** [발행일: 2026, A=1차 벤더 보고서이나 자사 홍보 편향 주의→핵심 수치는 A, 일반화는 B]:
  - **Rakuten 사례: vLLM(1,250만 LOC, 다중 언어)에 활성화 벡터 추출 메서드 구현 → Claude Code가 7시간 단일 자율 실행으로 완료, 참조 대비 99.9% 수치 정확도.** [A]
  - Augment Code 고객: CTO가 4~8개월 추정한 프로젝트를 Claude 기반 Augment로 **2주 만에 완료**. [B: 벤더 인용]
  - Trend 5 예측: COBOL/Fortran/DSL 등 레거시 언어 지원 확대 → 레거시 유지보수 가능. [C: 예측]
- **Augment Code "AI-Powered Legacy Code Refactoring"** [발행일: 2026, B=벤더]: 모든 계획된 변경에 예측적 영향 분석(impact analysis) → blast radius 테스트 자동 생성. Next Edit 워크플로로 수백 개 파일 일괄 편집을 단일 리뷰 창에서 수락, Remote Agents로 클라우드 병렬 리팩터(예: Log4j 1.x→2.x 수천 개 로깅문 마이그레이션, 저장소당 에이전트 1개). [B]
- **dev.to "How AI Coding Agents Work 2026"** 댓글(실무자) [발행일: 2026-05, C=커뮤니티]: "지저분한 저장소는 지저분한 에이전트를 만든다. 에이전트의 유효 지능은 코드베이스 가독성에 의해 제한 — 엉킨 레거시 모듈에 넣으면 자신감 있고 그럴듯하지만 미묘하게 틀린 PR을 생산". [C, 단 ②의 학술 발견과 일치]

### ④ 도구 호출·터미널 실행 자율성 [A]

- **hidekazu-konishi "Claude Code Features Reference 2026"** [발행일: 2026, B]: 도구 셋 명세 — `Read/Edit/Write`(파일), `Bash`(셸 임의 실행: 테스트·빌드·git·패키지매니저), `Glob/Grep`(검색), `Task`(서브에이전트 스폰), `TodoWrite`(다단계 추적). 권한 모드: Default → Auto-Accept Edits → Plan 사이클. [B]
- **cashandcache substack "Claude 18 Features 2026"** [발행일: 2026, B]: Auto 모드 = "10초마다 권한 묻지 않고 다단계 작업, 백그라운드 안전 체커가 위험 행동 차단". 다파일 장기 리팩터·빌드-테스트 루프에 적합. `/rewind`+체크포인트(매 변경 전 스냅샷, Esc 두 번으로 되돌리기). [B]
- **Swarmia "Five levels of AI coding agent autonomy"** [발행일: 2026, B]: Level 3(비동기 위임)이 2025-2026에 성숙 — GitHub Copilot coding agent(2025-05), Cursor background agents, **GitHub Agent HQ(2026-02)** = GitHub 내에서 이슈를 Copilot/Claude Code/Codex 에이전트에 할당. 에이전트가 repo 클론→격리 클라우드 환경 작업→CI 실행→draft PR 생성→리뷰 대기. [B]
- **morphllm "14 Best AI Coding Agents 2026"** [발행일: 2026, B]: Copilot CLI GA(2026-02-25) = 전문 서브에이전트 자동 위임(Explore/Task/Code Review/Plan) + autopilot 자율 실행. **OpenAI Codex 서브에이전트 GA(2026-03-14)**: 매니저-서브에이전트 패턴으로 저장소 전반 조율. [B]

### ⑤ 구현 정확도·반복 수정 — 벤치마크 갭이 핵심 [A]

- **morphllm "SWE-Bench Pro: Why 46% Beats 81%"** [발행일: 2026-03-01 검증, A 인용]:
  - SWE-bench **Verified**: 500 태스크, 12개 Python 저장소, 평균 변경 11줄(중앙값 4), 평균 ~1파일. **오염 높음**(공개 repo, OpenAI가 모든 프런티어 모델에서 학습 오염 확인 후 Verified 보고 중단).
  - SWE-bench **Pro**: 1,865 태스크, 41개 저장소(Python·Go·TS·JS), **평균 107.4줄 변경·4.1파일**, GPL+독점코드로 오염 저항.
  - SEAL 표준 스캐폴딩(250턴 제한): Opus 4.5 **45.9%**, Sonnet 4.5 43.6%, Gemini 3 Pro 43.3%, GPT-5(High) 41.8%. Verified의 같은 모델 80.9% → Pro 45.9% = **-35pp**. GPT-5 High는 ~55%→23.3%. [A]
  - WarpGrep v2 검색 서브에이전트 결합 시 Opus 4.6이 Pro 57.5%(Morph 내부). [B]
- **codingfleet "SWE-bench Pro Explained"** [발행일: 2026, B]: 2026-06 기준 Pro 리더보드 — Claude Opus 4.8 **69.2%**(Verified 88.6%, -19.4pp), Opus 4.7 64.3%, GPT-5.5 58.6%, DeepSeek V4 Pro 55.4%. [B; 일부 vendor-reported→해당 수치 C]
- **vals.ai SWE-bench Verified** [발행일: 2026, A]: 난이도별 해결률(Opus 4.8): <15분 93% / 15분-1시간 88% / **1-4시간 74% / >4시간 67%**. → 작업 호라이즌이 길수록 정확도 하락이 정량 확인됨. [A]
- **ICSE 2026 연구(The Software Lab)** [발행일: 2026, A 인용]: SWE-bench가 정답으로 수용한 패치의 **7.2~8.4%가 실제로는 전체 개발자 테스트 스위트에서 기능적 오류** → 보고 해결률이 절대 3.8~5.2pp 과대평가. [A]
- **DeepSWE 감사(Datacurve, VentureBeat)** [발행일: 2026-05, B]: SWE-bench Pro 검증 인프라의 **결합 오류율 ~32.5%**(잘못 수용 8.5% + 잘못 거부 24.0%). → 벤치마크 자체 신뢰도에도 주의 필요. [B]

> **교차 검증(주장: "다파일 실무 정확도는 단일파일보다 크게 낮다")**: ① morphllm(-35pp) ② vals.ai(작업시간↑→정확도↓) ③ arXiv 2604.02547(단순 패치도 아키텍처 추론 요구 시 전 에이전트 실패) — 3개 독립 출처 일치. [A]

### ⑥ 컨텍스트 한계 대응(긴 작업) [A/B]

- **Addy Osmani "Long-running Agents"** [발행일: 2026-04-28, B=업계 전문가 1차]:
  - "장기 실행 에이전트 = 여러 컨텍스트 윈도우·샌드박스에 걸쳐 수 시간~수주 진행, 실패 복구, 구조화 아티팩트 남기고 재개".
  - **3대 벽**: (1) **유한 컨텍스트** — 1M 토큰도 차고, "컨텍스트 rot"(윈도우가 찰수록 성능 저하)는 하드 리밋 훨씬 전에 시작. 24시간 실행은 어떤 윈도우에도 안 맞음. (2) **정렬 드리프트** — 원래 목표가 요약→재요약되며 충실도 상실("에이전트가 안 시킨 일을 함"의 주원인). (3) **검증** — 24시간 자율 활동 감사는 실제 인간-시간 문제.
  - 해법: **체크포인트-재개**(가장 흔한 다일 실패 = 컨텍스트 손실; 디스크에 중간 상태 기록, N단위마다 체크포인트), 모델 컨텍스트 밖 상태 레이어, 훅/저지로 드리프트 방어, 구조화 아티팩트(PR/커밋/테스트런)로 검증 가능화.
  - Anthropic Sonnet 발표 인용: 내부 테스트 **30시간+ 자율 코딩**, 11,000줄 Slack형 앱 생성. [B]
- **morphllm**: "Compact"(장기 에이전트용 verbatim 컨텍스트 압축) 같은 전용 제품 등장 = 컨텍스트 관리가 별도 시장. [B]
- **Augment Code Intent(2026 출시)** [B]: Coordinator 에이전트가 작업을 "living spec"으로 분해→병렬 전문 에이전트에 위임, spec 자동 갱신 = 컨텍스트 한계를 멀티에이전트로 우회. [B]

#### 자율 코딩의 품질 비용(중요 반증)
- **MSR 2026 Mining Challenge 연구(staggered diff-in-diff, AIDev 데이터셋)** [발행일: 2026, A=학술]: 에이전트 채택 후 **속도 이득은 front-loaded(에이전트가 첫 AI 도구일 때만, 이후 소멸)**, 반면 **품질 리스크는 지속** — 정적분석 경고 +~18%, 인지복잡도 +~39%. "지속적 에이전트 유발 기술부채". → AI 지원의 한계수익 체감. [A]
- 관련 MSR 2026 발표들: "When AI Code Doesn't Stick"(AI 에이전트의 reverted 변경), "Self-Admitted Technical Debt Generated by AI Coding Agents". [A: 발표 존재 확인]

### 참고(2025 배경)
- GitHub Copilot coding agent GA 2025-09(이슈→draft PR 자율). Replit Agent 3 200분 자율 런타임. → 2026 기능의 출발점. [배경, 결론 미반영]

---

## 세부 섹션: 도구별 2026 구현 역량 요약

| 도구 | 루프 자율성 | 다파일/코드베이스 | 대형/레거시 | 긴 작업 |
|------|-----------|-----------------|-----------|--------|
| **Claude Code** | terminal-native, Auto 모드, Bash 임의 실행 [B] | Full(50파일 rename 전파, 배치 분할), 1M 컨텍스트(Opus) [B] | vLLM 1,250만 LOC 7시간 99.9% [A] | Sonnet 30h+ 내부 테스트, /rewind 체크포인트 [B] |
| **OpenAI Codex** | `--full-auto` 샌드박스, 서브에이전트 GA(2026-03) [B] | 코드베이스 전반 리팩터(인간 리뷰) [B] | 보통 | 매니저-서브에이전트로 야간 실행 [B] |
| **Cursor** | Composer + 터미널, background agents | Full multi-file, codebase-wide Full [B] | 강함 | long-running agents(2026-02 추가) [B] |
| **GitHub Copilot** | Agent mode 루프, CLI GA(2026-02) 서브에이전트 [B] | Multi-file Full, codebase-wide **Partial**(10만+파일서 뒤처짐) [B] | 약함(대형서 열위) [B] | 비동기 클라우드(Agent HQ) [B] |
| **Augment Code** | Context Engine, Remote Agents 병렬 [B] | 400K+ 파일 컨텍스트, Next Edit 수백파일 일괄 [B] | **레거시 특화 포지셔닝** [B] | Intent 멀티에이전트 living spec [B] |

**스캐폴딩이 모델만큼 중요**: arXiv 2604.02547 — "LLM 능력이 프레임워크 설계를 압도. LLM이 개선되면 프레임워크 차이는 줄고 에이전트가 수렴". 단 morphllm은 검색 서브에이전트(WarpGrep) 결합으로 Pro +11.6pp 입증 → 단기적으로는 스캐폴딩이 여전히 유의미. [A/B]

---

## tavily 도구별 호출 횟수
- search: 6회
- extract: 5회 (morphllm Pro, addyosmani, arXiv 2604.02547, MSR 2026, kilo.ai+augmentcode)
- crawl: 0회
- map: 0회
- (serena 메모리 선확인: agentic-engineering-patterns, supplementary-research, indie-opp-C2-coding-review, dev-spec-8 재활용 — 머지율 벤치마크 METR/LinearB는 C2 메모리에서 인용)

---

## 확보 못한 정량 데이터(영향도)
- **도구별 동일 작업 1:1 헤드투헤드 실측**(같은 레거시 repo에 5개 도구 투입) — 부재. 영향: **중간**(벤더 사례·벤치마크로 간접 추정 중)
- **장기 실행(>10h) 성공률의 독립 검증 통계** — Anthropic 30h/Rakuten 7h는 단일 사례, 분포·실패율 부재. 영향: **큼**(긴 작업 신뢰성 일반화 약함)
- **검색량/채용 시계열**(이 D2 주제 특성상 직접 미시도) — 영향: 작음
- **SWE-bench Pro 벤더 보고 점수(MiniMax M3, GLM 5.1, Opus 4.8 등)의 독립 재현** — DeepSWE 감사가 검증 인프라 32.5% 오류 지적 → 절대 수치는 C 신뢰. 영향: **중간**(순위·추세는 유효, 절대값은 주의)
- **한국 시장/한국어 코드베이스 대응** — 부재. 영향: 작음

---

## 결론 강도 + 무효화 조건

**결론 강도: 잠정 (확정에 근접)**
- **근거 집계:** A 데이터 ~9건(Anthropic 1차 보고서, morphllm/SEAL, vals.ai, ICSE 2026, MSR 2026, arXiv 2604.02547 등), B 데이터 ~12건, C 데이터 ~4건.
- **확정으로 볼 수 있는 부분:** 에이전틱 루프 표준화(①), 다파일 변경 성숙(②), Verified↔Pro 갭 존재(⑤) — 3개 모두 다출처 A 교차.
- **잠정인 부분:** 대형/레거시 실세계 신뢰성(단일 벤더 사례 의존), 긴 작업 성공률 일반화.

**무효화 조건:**
1. SWE-bench Pro(또는 후속 오염저항 벤치)에서 최상위 모델이 **>85% 다파일 실무 정확도** 달성 + DeepSWE급 독립 감사로 검증 → "구현 정확도 갭 존재"(결론3) 무효화.
2. MSR류 후속 종단 연구에서 **자율 에이전트 기술부채 증가가 재현되지 않음**(품질 안전장치 내재화) → "지속적 기술부채"(결론5) 약화.
3. 컨텍스트 rot/드리프트를 구조적으로 해결한 상태 레이어가 표준화되어 **다일 자율 실행 실패율이 독립 통계로 한 자릿수** 입증 → "긴 작업이 최대 과제" 무효화.
4. Rakuten/Augment 류 사례가 다수 독립 출처로 재현(벤더 외) → 대형 레거시 결론이 잠정→확정 승급.
