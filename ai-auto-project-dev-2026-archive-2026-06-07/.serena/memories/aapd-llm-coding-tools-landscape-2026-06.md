# aapd D4 — LLM 코딩 도구 지형(설계→구현→테스트) 2026-06

**조사일:** 2026-06-07 | slug=llm-coding-tools-landscape | 프로젝트=ai-auto-project-dev-2026
**상세본:** topics/ai-auto-project-dev-2026/research/llm-coding-tools-landscape-2026-06.md
**검색 쿼리(모두 start_date=2026-01-01):** Claude/Cursor/Codex/Copilot 2026 비교 · best LLM coding agent end-to-end · Devin/Windsurf 2026 · Codex GPT-5.5 · Copilot agent 2026 · Claude Code plan/subagent/SWE-bench · Cursor Composer 2.5 · Antigravity 2026

## 핵심 결론(잠정)
1. 2026 상반기 6개 도구 메이저 출시, "다중 에이전트 오케스트레이터"로 수렴 [A]
2. 설계: 명시적 plan/spec 모드 표준화 (Claude Plan Mode, Codex AGENTS.md, Antigravity /goal·/grill-me, Devin 편집가능 plan) [A스펙/B]
3. 테스트·검증 최강 = Devin 2.2 (computer-use 자체실행→self-verify→auto-fix→PR). Claude `/ultrareview`, Antigravity 브라우저 검증, Copilot PR/CI [A]
4. 구현 자율성 최상위 = Claude Code(Opus 4.7, Verified 87.6%/Pro 64.3%) vs Codex(GPT-5.5, Verified 88.7%·Terminal-Bench 82.7%). 벤더별 다른 벤치라 우열은 B [A수치/B판정]
5. 가격격변: Copilot 2026-06-01 사용량과금(반발), Codex Plus 쿼터 악화, Cursor Composer 2.5 태스크 $0.07, Devin $500→$20 [A]

## 2026 신버전 핵심
- **Claude Code**: Opus 4.7(2026-04-16, $5/$25), xhigh 기본, /ultrareview, Agent Teams, 네이티브CLI, Plan Mode(read-only 8툴), Superpowers(/brainstorm→/write-plan→/execute-plan), 29-hook. **[2026-06-07 확장조사]** 신기능 추가: ① 공식 "Code Review" 제품(claude.ai admin, PR마다 멀티에이전트+verification→인라인 코멘트, @claude review 수동 트리거) [A], ② `/code-review` 플러그인(anthropics/claude-code 내장, 병렬 서브에이전트·confidence scoring 80·gh CLI --comment) [A], ③ `/ultrareview` Pro/Max 클라우드 멀티에이전트 딥리뷰(2026-04) [B], ④ Opus 4.8 Dynamic Workflows("/workflows", 수백 병렬 서브에이전트) [A], ⑤ Claude Finance 에이전트 팩(market researcher 등, mindstudio 플러그인) [B]. `claude-code-action@v1` GitHub Actions 통합(on: pull_request → /code-review → PR 코멘트) [A].
- **Cursor**: Composer 2.5(2026-05-18, Kimi K2.5 MoE, Index 62=3위), 태스크 $0.07std/$0.44fast, Teams 개편(2026-06 Std$32/Prem$96), Bugbot, 4월 agent-first 피벗
- **OpenAI Codex**: GPT-5.5(2026-04-23, $5/$30, 토큰40%↓), AGENTS.md, 멀티에이전트 worktree, 컴퓨터유즈+90플러그인, "Codex for every role"(2026-06-02), Plus쿼터 악화
- **GitHub Copilot**: 2026-06-01 PRU→AI Credits 사용량과금(fallback폐지, 코드리뷰=Actions분+크레딧), 기본가동결(Pro$10/Pro+$39/Biz$19/Ent$39), Max$100, BYOK, GitHub워크플로 우위
- **Windsurf→Devin Desktop**(2026-06-02 OTA): 4서피스(Desktop/Cloud/CLI/Review), Agent Command Center(Kanban)+Spaces, Cascade→Devin Local(Rust, 토큰30%↓)
- **Devin**: 2.2(2026-02, self-verify/auto-fix/computer-use테스트), $500→$20, Cognizant제휴(2026-01-28), 리뷰6.5/10
- **Google Antigravity**: 2.0(I/O 2026, 독립데스크톱, 동적서브에이전트·hooks·Scheduled Tasks·worktree·CLI), Managed Agents(Gemini API 3.5 Flash), /goal·/grill-me·/browser, AI Ultra$100~, Work Done 쿼터. spec자동검증 미문서화

## 1차 출처(extract 확인)
- cognition.ai/blog/introducing-devin-2-2 (self-verify/auto-fix)
- openai.com/index/introducing-gpt-5-5 (가격·테스트사전예측)
- cursor.com/blog/teams-pricing-june-2026 + artificialanalysis.ai (Composer 2.5)
- github.blog usage-based billing + docs.github.com
- antigravity.google/blog (2.0) + blog.google I/O 2026
- techsy.io/vellum.ai (Opus 4.7 87.6%)

## tavily 호출: search 8(유효7) / extract 1(2URL) / crawl 0 / map 0. serena 재활용: antigravity-usage·models-benchmark(2026-02)

## 확보못함(영향): Antigravity 2.0 전용 SWE-bench(중) / 동일하니스 독립벤치(큼→우열B) / 채택 점유율 시계열(중) / Devin false-pass율(중)

## 무효화 조건: 통합 독립벤치가 Claude/Codex 우열 역전 / Antigravity 2.0 벤치 큰 차이 / Copilot 사용량과금 실측비용 하락 / Devin self-verify false-pass 高
