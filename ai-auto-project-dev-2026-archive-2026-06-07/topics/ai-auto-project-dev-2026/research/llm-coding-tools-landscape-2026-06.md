# D4 — LLM 코딩 도구 지형 (설계→구현→테스트 역량 중심) 2026

**조사일:** 2026-06-07 | **slug:** llm-coding-tools-landscape | **담당:** D4 서브 에이전트
**대상 도구:** Claude Code · Cursor · OpenAI Codex · GitHub Copilot agent · Windsurf(→Devin Desktop) · Devin · Google Antigravity
**평가 기준:** ① 2026 신버전 ② 설계 역량(plan/spec) ③ 구현 자율성 ④ 테스트·검증 통합 ⑤ 가격·정책 ⑥ 포지셔닝·차별점

---

## 핵심 결론 (등급)

1. **2026년 모든 주요 도구가 "단일 채팅 보조"에서 "다중 에이전트 오케스트레이터"로 수렴.** 7개 중 6개가 2026 상반기에 메이저 버전을 출시(Antigravity 2.0, Devin 2.2, GPT-5.5/Codex, Copilot 과금개편, Cursor Composer 2.5, Claude Opus 4.7). **[A]**
2. **설계(plan/spec) 역량 — 명시적 "계획 모드" 표준화.** Claude Code(Plan Mode·read-only 8툴), Codex(AGENTS.md 계층 지시), Antigravity(/goal·/grill-me), Devin(편집 가능한 plan 우선 제시). spec-driven은 Kiro·Antigravity Science/Modern Web Skills가 선도. **[A 스펙 / B 평가]**
3. **테스트·검증 통합 — Devin 2.2가 가장 앞섬.** computer-use로 자체 실행→self-verify→auto-fix 후 PR 제출(2026-02). Claude Code `/ultrareview`(백그라운드 다단계 리뷰), Antigravity 브라우저 서브에이전트 검증, Copilot은 PR/CI 통합·코드리뷰. **[A]**
4. **구현 자율성 — 최상위는 Claude Code(Opus 4.7, SWE-bench Verified 87.6%) vs Codex(GPT-5.5, Verified 88.7% 주장·Terminal-Bench 2.0 82.7%).** 벤더별 다른 벤치(Anthropic=SWE-bench Pro 64.3%, OpenAI=Verified) 발표로 직접 비교 주의. **[A 수치 / B 우열판정]**
5. **가격 정책 격변: Copilot은 2026-06-01 사용량 기반(AI Credits)으로 전환(반발 큼), Codex Plus는 GPT-5.5 도입 후 쿼터 체감 악화, Cursor Composer 2.5는 태스크당 $0.07로 비용 파괴, Devin은 $500→$20로 인하.** **[A]**

**결론 강도: 잠정** (스펙/가격=A 다수, 도구간 우열·채택규모=B/C)

---

## 도구별 비교표

| 도구 | 2026 신버전(발행일) | 설계(plan/spec) | 구현 자율성 | 테스트·검증 통합 | 가격·정책 | 차별점 |
|------|------|------|------|------|------|------|
| **Claude Code** | Opus 4.7 기본 탑재(2026-04-16), xhigh 기본 effort, `/ultrareview`, Agent Teams/Agent View, 네이티브 바이너리 CLI. **[2026-06-07 확장조사]** Opus 4.8 Dynamic Workflows("/workflows", 수백 병렬 서브에이전트), 공식 "Code Review" 제품(claude.ai admin 활성화, PR마다 멀티에이전트+verification 인라인 코멘트, @claude review 수동 트리거), "/ultrareview" Pro/Max 클라우드 멀티에이전트 딥리뷰(2026-04), "Claude Finance" 사전정의 에이전트 팩(market researcher 등, mindstudio 플러그인) | Plan Mode(read-only 8툴: Read/Glob/Grep/LS/WebSearch/WebFetch/Task/AskUserQuestion), Superpowers 스킬(/brainstorm→/write-plan→/execute-plan), CLAUDE.md | 매우 높음. SWE-bench Verified 87.6%, Pro 64.3%(벤더 최고치). 멀티파일/대규모 리팩터 강점, 1M 컨텍스트 | `/ultrareview` 백그라운드 다단계 리뷰, execute-plan 서브에이전트 2단계 리뷰, TDD 스킬(테스트 전 코드 삭제), 29-hook 시스템. **[2026-06-07 확장조사]** `/code-review` 플러그인(공식, anthropics/claude-code 내장, 다수 서브에이전트 병렬·confidence scoring·gh CLI 인라인 코멘트, --comment 옵션), Code Review 제품(PR 멀티에이전트 검증→false-positive 제거→인라인 코멘트) | $20 Pro(주 10~20세션)/$100 Max. 모델 락인·사용량 제한이 약점 | 터미널 네이티브 + 스킬/훅/서브에이전트 거버넌스. "가장 능력 높은 자율 에이전트" |
| **Cursor** | Composer 2.5 인하우스 모델(2026-05-18, Kimi K2.5 기반 MoE), 4월 "agent-first interface"로 전환 | Composer 시각적 멀티파일 plan-and-apply, 모델 선택 자유, rules/skills/hooks | 높음. Composer 2.5 = Artificial Analysis Coding Index 62(3위, Opus 4.7 max 66·GPT-5.5 65 다음). SWE-bench Multilingual 79.8%, CursorBench v3.1 63.2% | Bugbot 에이전틱 코드리뷰, 클라우드/백그라운드 에이전트, 인라인 diff 리뷰가 강점(IDE 내 즉시 검증) | Pro $20(Composer/Auto $20 포함, 태스크 $0.07). Teams(2026-06 개편): Standard $32, Premium $96/seat(연납). 태스크당 비용 최저($0.07 std/$0.44 fast) | AI 네이티브 IDE. 비주얼 diff·Tab 자동완성·인하우스 저비용 모델 |
| **OpenAI Codex** | GPT-5.5("Spud", 2026-04-23) 탑재, "Codex for every role"(2026-06-02), Mac 컴퓨터유즈·90+ 플러그인·인앱 브라우저 | AGENTS.md 계층적 프로젝트 지시(탐색/테스트/리뷰 표준), plan 우선, 자율 reasoning | 매우 높음. SWE-bench Verified 88.7%(OpenAI 주장), Terminal-Bench 2.0 82.7%(터미널/시스템 우위). 멀티시간 자율 리팩터, 멀티에이전트 worktree | GPT-5.5가 테스트·리뷰 필요를 사전 예측(공식). Codex SDK로 CI/CD 임베드, 멀티샌드박스 병렬 | API $5/$30(1M, 5.4 대비 2x), Plus $20 GPT-5.5 15-80 msg/5h(쿼터 체감 악화·반발), Pro $200 무제한. ChatGPT 번들 | OS레벨 샌드박스, ChatGPT 계정 연동 로컬+클라우드, AGENTS.md 표준 |
| **GitHub Copilot agent** | 2026 agent로 진화(PR 오픈·리뷰 응답·테스트 실행), 2026-06-01 사용량 기반 과금 전환 | plan 가능하나 비주류. 이슈→PR 비동기 에이전트, GitHub 워크플로 중심 | 중상. 복잡 리팩터는 Claude Code/Codex에 뒤짐. GitHub-flavored 작업(이슈 트리아지·PR코멘트·CI실패)은 우위 | PR/CI 깊은 통합, Copilot 코드리뷰(GitHub Actions 분 + AI Credits 소모), 자동 테스트 작성 | 기본가 동결(Pro $10/Pro+ $39/Business $19/Enterprise $39, 각 동액 AI Credits), Max $100. 2026-06-01 PRU→AI Credits 전환(fallback 폐지, 사실상 인상 반발) | 최광범위 IDE 지원·최대 엔터프라이즈 기반, BYOK. "incumbent 추격자" |
| **Windsurf → Devin Desktop** | Windsurf가 Devin Desktop으로 리브랜딩(2026-06-02 OTA). Cascade→Devin Local(Rust 재작성, 토큰 30%↓, 서브에이전트) | Agent Command Center(Kanban), Spaces(에이전트간 컨텍스트 공유), plan→delegate→review | 높음. 로컬+클라우드 에이전트 한 화면 관리, 멀티에이전트 병렬 | Devin Review 포함(diff마다 코드리뷰), Devin Cloud 자율 검증 상속 | 가격·설정·확장 그대로 승계. (구 Windsurf/Devin Desktop Teams ~$4,800/년 10인 추정 B) | "에이전트 매니저를 감싼 풀 IDE". 4서피스(Desktop/Cloud/CLI/Review) 통합 |
| **Devin (Cloud)** | Devin 2.2(2026-02경) — 자체 테스트·self-verify·auto-fix. 3x 빠른 시작. Cognizant 전략제휴(2026-01-28) | 코드 작성 전 편집·재정렬·승인 가능한 상세 plan 제시. SDLC 통합 UI | 최고 자율성(연구→계획→코드→테스트→PR end-to-end). 단 모호한 요구·복잡 아키텍처에서 품질 저하 | **최강.** computer-use로 웹+데스크톱 앱 실행 테스트, self-verify, Devin Review Autofix(PR 전 자체 수정), 스크린 녹화 회신 | $500→$20/mo 인하(Devin 2.0 이후), 신규 $10 크레딧. 리뷰 점수 6.5/10(novel but inconsistent B) | "가장 자율적인 AI SW 엔지니어". 자체 클라우드 환경(브라우저/터미널/에디터) |
| **Google Antigravity** | **Antigravity 2.0**(I/O 2026, 독립 데스크톱 앱) — 동적 서브에이전트·비동기 작업·hooks·Scheduled Tasks·worktree·프로젝트. CLI 추가 | /goal(완료까지 무중단), /grill-me(구현 전 질문), /browser(명시적 브라우저 제어). spec-compliance 자동검증은 미문서화(아티팩트+사람 리뷰 의존) | 높음. 멀티에이전트 병렬, 3서피스(에디터·터미널·통합 Chrome). Gemini 3 Pro 기반 SWE-bench Verified 76.2% | 브라우저 서브에이전트로 UI 검증, 아티팩트 트레일. 단 living-spec 검증 레이어 부재(post-hoc 문서 성격) | 무료 티어 있음(전 모델). AI Pro $20/AI Ultra $100~$200, 5h 롤링 쿼터(Work Done 기준). 쿼터 빡빡 보고 다수 | 에이전트-퍼스트 GUI 개척자. Managed Agents(Gemini API), Science/Firebase/Android Skills |

---

## 상세 근거 ([발행일] + A/B/C)

### Claude Code
- Opus 4.7 GA 2026-04-16(Claude.ai/API/Claude Code/Bedrock/Vertex/Foundry), 가격 $5/$25 동결, SWE-bench Verified 87.6%(←80.8%), Pro 64.3%(←53.4%), xhigh 기본 effort, `/ultrareview` 백그라운드 다단계 리뷰, 태스크 예산 베타. [발행일: 2026-05, techsy.io/vellum.ai] **[A 스펙]**
- Plan Mode read-only 8툴 명시(Read/Glob/Grep/LS/WebSearch/WebFetch/Task/AskUserQuestion), 쓰기·실행 불가. [발행일: 2026, codewithmukesh.com] **[B]**
- Superpowers 스킬: /brainstorm→/write-plan(2-5분 태스크·정확한 파일경로·검증단계)→/execute-plan(태스크별 fresh 서브에이전트 2단계 리뷰), TDD(실패 테스트 전 코드 삭제). [발행일: 2026, firecrawl.dev] **[B]**
- 29-hook 시스템·CLAUDE.md 거버넌스. [발행일: 2026, medium unicodeveloper] **[B]**

#### [2026-06-07 확장조사] Claude Code 2026 신기능 추가
- **Code Review 제품(공식):** claude.ai admin 패널에서 활성화. PR 열림/푸시마다 Anthropic 인프라 멀티에이전트가 관점별 감사 수행 → verification 단계로 false-positive 제거 후 PR 인라인 코멘트 게시. `@claude review` 로 수동 트리거 가능. [발행일: 2026, code.claude.com/docs/en/code-review] **[A]**
- **`/code-review` 플러그인(공식, anthropics/claude-code 내장):** 다수 서브에이전트를 병렬로 생성해 보안/성능/가독성 등 관점별 감사 후 confidence scoring(기본 임계값 80)으로 false-positive 필터. `--comment` 옵션으로 gh CLI를 통해 PR 인라인 코멘트 게시. `commands/code-review.md`에서 임계값·관점 조정 가능. [발행일: 2026, github.com/anthropics/claude-code, Boris Cherny] **[A]**
- **`/ultrareview`(Pro/Max, 클라우드 멀티에이전트 딥리뷰, 2026-04):** 기존 백그라운드 다단계 리뷰에서 클라우드 멀티에이전트 병렬 딥리뷰로 강화. Pro/Max 플랜 전용. [발행일: 2026-04, 커뮤니티/releasenotes] **[B]**
- **Opus 4.8 Dynamic Workflows / `/workflows`:** 수백 개 병렬 서브에이전트 동적 조율 기능. 대규모 코드베이스 분석·멀티태스크 동시 실행에 사용. [발행일: 2026, mindstudio/Anthropic Dynamic Workflows] **[A]**
- **Claude Finance 사전정의 에이전트 팩:** market researcher, financial analyst 등 역할별 에이전트를 Claude Code 플러그인으로 번들 제공(mindstudio). 시장조사→PM 명세 워크플로의 프론트엔드 자동화에 활용 가능. [발행일: 2026, mindstudio Claude Finance] **[B]**
- **GitHub Actions 통합:** `claude-code-action@v1` — `on: pull_request types:[opened,synchronize]` 트리거로 `/code-review` 또는 자유 리뷰 프롬프트 실행, PR 코멘트 게시. [발행일: 2026, code.claude.com/docs/en/github-actions] **[A]**

### Cursor
- Composer 2.5 출시 2026-05-18, Moonshot Kimi K2.5 기반 MoE(자체 컴퓨트 ~85%), Artificial Analysis Coding Agent Index 62(3위), 태스크 $0.07(std)/$0.44(fast). [발행일: 2026-05, artificialanalysis.ai 1차] **[A]**
- SWE-bench Multilingual 79.8%, CursorBench v3.1 63.2%. [발행일: 2026-05, lushbinary] **[B]**
- Teams 개편 2026-06: Standard $32/Premium $96(연납), Composer 전용 사용 풀 추가. [발행일: 2026-06, cursor.com 1차] **[A]**
- 4월 "agent-first interface"로 피벗(IDE-first 한계 인정). [발행일: 2026, uvik.net] **[B]**

### OpenAI Codex
- GPT-5.5 출시 2026-04-23(첫 완전 재학습 베이스 since GPT-4.5), API $5/$30(1M, 5.4 대비 2x), ~40% 토큰 효율↑. [발행일: 2026-04, openai.com 1차] **[A]**
- 공식: 시니어 엔지니어 평가 시 "테스트·리뷰 필요를 사전 예측, 명시 프롬프트 없이". 멀티에이전트 worktree, 로컬+클라우드. [발행일: 2026-04, openai.com 1차] **[A]**
- SWE-bench Verified 88.7%·Terminal-Bench 2.0 82.7%(GPT-5.5). [발행일: 2026, medium unicodeveloper] **[B — 벤더 주장, 교차검증 한정]**
- Codex 컴퓨터유즈+90+ 플러그인 Mac(2026-04-27 뉴스레터), "Codex for every role" 2026-06-02. [발행일: 2026, medium nlplanet/openai] **[B]**
- Plus 쿼터: GPT-5.5 15-80 msg/5h(5.4의 20-100보다 적음), 태스크 ~14크레딧(5.4 ~7) → 반발. [발행일: 2026, reddit r/codex] **[C — 커뮤니티]**

### GitHub Copilot
- 2026-06-01 PRU→AI Credits 사용량 기반 전환, 기본가 동결(Pro $10/Pro+ $39/Business $19/Enterprise $39 + 동액 크레딧), Max $100, fallback 폐지, 코드리뷰가 Actions 분 추가 소모. [발행일: 2026-06, github.blog/docs 1차] **[A]**
- 2026 agent: 이슈→PR, 리뷰 응답, 테스트 실행. 복잡 리팩터는 뒤지나 GitHub 워크플로 우위. [발행일: 2026-04, admix.software] **[B]**
- 4/20~ 신규가입 일시중단, BYOK 가능. [발행일: 2026, docs.github.com/community] **[A]**

### Devin / Windsurf→Devin Desktop
- Devin 2.2: computer-use 자체 테스트(웹+데스크톱 앱), self-verify, auto-fix, PR 전 자체 리뷰/수정, 3x 빠른 시작. [발행일: 2026, cognition.ai 1차 extract] **[A]**
- Windsurf→Devin Desktop 2026-06-02 OTA, 4서피스(Desktop/Cloud/CLI/Review), Cascade→Devin Local(Rust, 토큰 30%↓). [발행일: 2026-06, devin.ai/docs.devin.ai 1차] **[A]**
- Cognizant 전략제휴 2026-01-28(엔터프라이즈 SDLC). [발행일: 2026-01, cognizant PR 1차] **[A]**
- 가격 $500→$20, 리뷰 6.5/10(inconsistent). [발행일: 2026, morphllm.com] **[B/C]**

### Google Antigravity
- Antigravity 2.0 I/O 2026 독립 데스크톱앱: 동적 서브에이전트·비동기 작업·hooks·Scheduled Tasks·worktree·projects, CLI, Managed Agents(Gemini API, 3.5 Flash 기반). AI Ultra $100~ 신설. [발행일: 2026, antigravity.google/blog.google 1차] **[A]**
- /goal·/grill-me·/browser 슬래시 커맨드, 3서피스(에디터·터미널·Chrome). spec-compliance 자동검증 미문서화(아티팩트+사람 리뷰). [발행일: 2026, antigravity.google/augmentcode] **[A 스펙 / B 검증평가]**
- 모델 7종(Gemini 3 Pro/Flash·Claude Sonnet/Opus 4.5·GPT-OSS), Gemini 3 Pro SWE-bench Verified 76.2%. [참고: 2026-02 메모리 antigravity-models-benchmark] **[A 당시]**
- Work Done 기준 5h 롤링 쿼터, 쿼터 빡빡 보고. [발행일: 2026-03, discuss.ai.google.dev / 2026-02 메모리] **[B]**

### 참고 (2025 배경)
- Cognition이 2025-07 Windsurf 인수 → 2026-06 Devin Desktop 통합으로 귀결.
- Antigravity IDE 2025-11 최초 출시(에이전트-퍼스트 GUI 개척) → 2026 2.0.

---

## 교차 확인 (주장당 3+ 출처)
- **Claude Code 자율성 최상위:** sitepoint(8파일 자율완료+lint) + uvik(SWE 80.8% vs Codex 56.8%) + nxcode(80.8% Verified, 1M) + techsy(87.6% Opus 4.7). **[A]**
- **Devin 테스트 자율성 최강:** cognition.ai 1차(self-verify/auto-fix) + mightybot(most autonomous) + blaxel(full loop research→test) + vellum(start to finish). **[A]**
- **Copilot 과금 전환 반발:** github.blog 1차 + community discussion + reddit r/GithubCopilot + youtube webinar. **[A 사실 / C 반발 정성]**
- **벤치 벤더 분리(Verified vs Pro):** medium unicodeveloper("Benchmark Deception") + vellum + dev.to danishashko. **[B]**

## tavily 도구별 호출 횟수
- **search: 8회** (그중 1회는 topic=news 미지원 오류로 재실행 불요, 유효 7회)
- **extract: 1회** (2 URL: cognition.ai Devin 2.2, openai.com GPT-5.5 — 둘 다 1차 본문 확인)
- **crawl: 0회**
- **map: 0회**
- serena 메모리 선확인: antigravity-* 8건 + claude-code-* 등 14파일 Grep 후 2건 재활용(usage·models-benchmark)

## 확보 못한 정량 데이터 (영향도)
- **Antigravity 2.0 정확한 가격표·2026 SWE-bench 갱신치** — 영향 중간. 2.0 모델은 Gemini 3.5 Flash 하니스로 추정되나 2.0 전용 SWE-bench 미확보(2026-02 Gemini 3 Pro 76.2% 인용).
- **각 도구의 독립 SWE-bench(동일 하니스) 측정치** — 영향 큼. 벤더가 서로 다른 변형(Verified vs Pro) 발표 → Claude Code vs Codex 우열은 B 등급.
- **2026 실측 채택 점유율 시계열** — 영향 중간. JetBrains 1월·Pragmatic Engineer 2월 인용은 B(스니펫).
- **Devin 2.2 정확 출시일** — 영향 작음(2026-02 추정, Desktop 기본화 2026-02-24 기준).
- **Windsurf/Devin Desktop 정확 가격** — 영향 작음(제3자 추정 ~$4,800/년 10인).

## 결론 강도 + 무효화 조건
- **강도: 잠정**
- **근거:** A 데이터 다수(공식 릴리스/가격/벤치 1차), B 다수(우열·채택), C 소수(커뮤니티 반발).
- **무효화 조건:**
  1. 동일 하니스 독립 벤치(예: Artificial Analysis 전 도구 통합)가 Claude Code/Codex 우열을 뒤집으면 결론 4 변경.
  2. Antigravity 2.0 전용 SWE-bench가 76.2%와 크게 다르면 Antigravity 위치 조정.
  3. Copilot 사용량 과금이 실측 비용을 크게 낮추는 것으로 판명되면 결론 5의 "인상" 평가 완화.
  4. Devin self-verify의 실제 false-pass율이 높게 측정되면 결론 3(테스트 우위) 하향.
