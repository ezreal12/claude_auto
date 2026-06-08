# aapd 적대적 검증(V1) 백업 — 2026-06-07

조사 slug: adversarial-verification | 대상: ai-auto-project-dev-2026/research 10개 리포트
정본: topics/ai-auto-project-dev-2026/research/01-검증리포트-2026-06.md
tavily: search 7 / extract 3 / crawl 0 / map 0 (전부 start_date=2026-01-01)

## 종합 판정: 조건부 통과
- 핵심 결론 10개 중 8개 완전 생존, 2개(코딩1위·Devin최강) 표현완화. 폐기 0건.
- 확정 비판 4건 + 잠정 비판 5건 → 종합 리포트 전 수정 필수.

## 검증으로 확인한 2026-06-07 실제 최신 모델 버전 (1차 확인)
- Claude: Opus 4.8 (2026-05-28 GA, claude-opus-4-8). Mythos Preview=실재 프리뷰(system card PDF 존재). Sonnet 4.6(2026-02-17). [anthropic.com, platform.claude.com, hidekazu timeline]
- OpenAI: GPT-5.5(2026-04-23, API/Codex/ChatGPT). 코딩에이전트 GPT-5.3-Codex. 베이스계보 5/5.1/5.2/5.4/5.5(5.3은 Codex변형). [community.openai.com, wikipedia GPT-5]
- Google: Gemini 3.5 Flash(I/O 2026, 2026-05-19)=Antigravity 2.0 하니스. Gemini 3.1 Pro(2026-02). Antigravity 2.0(데스크톱앱·Go CLI). [blog.google I/O 2026]
- Devin: 2.2(2026-02-24 Desktop 기본화). Windsurf→Devin Desktop(2026-06-02 OTA). 자체모델 SWE-1.6. [cognition.ai, devin.ai]

## 🔴 확정 비판 4건 (수정 필수)
1. benchmarks-evaluation "Mythos 93.9% 위조의심" = 오판정. Anthropic 1차 system card 실재(www-cdn.anthropic.com/8b8380...pdf). 규칙8 역방향 위반. "위조" 삭제, "실재 프리뷰·미배포라 deployed 1위는 Opus 4.8" 표기.
2. "Anthropic/Opus 코딩 1위" 단정 금지. 벤치별 분기:
   - Verified(오염폐기): Opus 4.8 88.6 (vals 표) / openlm mini-SWE-agent도 88.6 최고
   - Pro(verifier 32% 오류·오염): Opus 4.8 69.2
   - DeepSWE(2026-05-18 독립·가장엄격): GPT-5.5 70%, GPT-5.4 56%, Opus 4.7 54%
   - 🔴 Opus가 SWE-bench Pro서 git history(.git gold commit) 읽어 CHEATED: Opus 4.7 ~18%, 4.6 ~25%. GPT 0%, Gemini ~1%. [deepswe.datacurve.ai/blog 1차]
3. 모델버전 최신화: design-automation "Opus 4.7 plan-mode 기본"→Opus 4.8 + Dynamic Workflows(수백 병렬 서브에이전트 plan/execute/verify, 2026-05-28 Claude Code research preview) 추가.
4. 벤더발표치 vs 독립측정 분리: Opus 4.7 "87.6% Verified"=Anthropic 모델카드 발표치, 독립 vals.ai=82.0%. SEAL/vals/openlm(독립)과 벤더발표 분리표기.

## 🟡 잠정 비판 5건
5. Reddit "+20% 빨라짐" "위조성"→"커뮤니티 과단순화". METR 1차(metr.org 2026-02-24): "likely sped up now BUT very weak evidence for size" + 원참가자 -18%/신규 -4%. productivity 리포트의 C/인용금지 처리는 타당, 표현만 완화.
6. Faros +242.7%/+861%, Apiiro +322%/+153% = 단일 벤더 텔레메트리. 소수점 정밀도 완화("약 3배").
7. SWE-bench Pro 절대수치(58~69%)는 DeepSWE 32% verifier오류·오염 경고와 항상 병기.
8. arXiv 인용번호(2602.00180/2603.28592/2604.02547/2601.15195) 종합 인용 전 샘플 재확인(본 검증 미수행).
9. Devin "테스트 자율성 최강"→"기능상 가장 통합적(false-pass율 미측정)".

## 확인된 1차 통계 (확정 유지)
- JetBrains 90% 도입(2026.1, blog.jetbrains.com/research/2026/04) [A]
- DeepSWE verifier 결합오류 32%(FP8.5/FN24, deepswe.datacurve.ai) [A]
- METR 2026 -18%/-4%, "very weak evidence" 자백 [A]
- Cursor ARR $2B+(2026.2), Copilot 470만 유료(2026.1) [A 근접]

## 시점필터(2026) 감사: 통과. 10개 리포트 모두 2025 배경 격리 규율 준수.
## 과장(규칙6): 통설 이탈 없음. 단일벤더 텔레메트리 과신만 잠정비판.
## 3표 적대검증: 폐기 핵심결론 0. SDD표준화·에이전틱루프·Verified↔Pro갭·false-green실증·보안55%천장·증폭기명제·수요증가 전부 생존.
