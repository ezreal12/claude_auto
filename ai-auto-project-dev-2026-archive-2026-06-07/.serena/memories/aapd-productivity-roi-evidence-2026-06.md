# aapd-productivity-roi-evidence-2026-06

조사: P2 생산성/ROI 실증 (ai-auto-project-dev-2026) · 2026-06-07
검색쿼리: AI coding productivity study 2026 / DORA report 2026 / AI coding ROI enterprise case / AI productivity paradox 2026 / team roles 2026 / DORA ROI report 2026
원문: topics/ai-auto-project-dev-2026/research/productivity-roi-evidence-2026-06.md

## 핵심 결론 (잠정 — 양방향 강함, 순효과 조직 조건부)
1. **직접 측정상 "빠르다" 약함 [A]:** METR 2025 -19%, 2026 후속 -18%(원참가자)/-4%(신규), CI가 0 가로지름. METR 자백 "selection effects → 매우 약한 증거". → Reddit "+20% 빨라짐" 헤드라인은 원문과 불일치(위조성, 인용금지).
2. **체감≠실측 (인지격차) [A]:** DX/Laura Tacho 측정 생산성 ~10% 정체(4.2M개발자). 코딩 빨라지나 리뷰·검증 무거워져 상쇄.
3. **품질·인시던트 악화 [A]:** Faros "Acceleration Whiplash" — PR당 인시던트 +242.7%(3X), 버그 +28.7%, churn +861%(10X), 리뷰 5X.
4. **ROI 양수지만 벤더 10x 과장 [B]:** 현실 1.6~3.5x(상위 4~6x). DORA 2026 ROI모델 500인 $11.6M(가정치, 비판자 "brochure").
5. **결정변수=조직 시스템(증폭기) [A]:** DORA 2025·2026 일관 "AI는 amplifier" — 잘하는팀↑ 못하는팀 역기능↑. DX: 인시던트 2배기업 ↔ -50%기업 공존.

## 주요 수치 (출처·[발행]·등급)
- METR -19%/-18%/-4% [metr.org 2026-02][A]
- 측정 생산성 ~10% 정체, AI코드 26.9% [DX/Tacho 2026-02][A]
- 인시던트+242.7%/버그+28.7%/churn+861% [Faros 2026][A]
- toil 24% 불변, AI코드 42%, 신뢰 29%(2024 40%↓) [Sonar 2026-01][A]
- 하루 31% 미추적 AI후속작업, 리더 89%↑생산성 but 81%↑after-code [Jyoti Bansal 2026][B]
- ROI 2.5~3.5x(예시1.6x), 절감 3~5h/주 [larridin 2026][B]
- DORA ROI 500인 $11.6M/년 [DORA 2026.01/InfoQ 2026-05][B]
- 전사 AI ROI 1.7x, 5%만 실질수익 [Capgemini/McKinsey 2026][B]
- 주니어 채용-9~10%(Harvard)/공고-49%, BLS +15%(2034), IBM 3배증원(반례) [B]
- 주니어 +40% 이득 but 이해도-17% [Sonar/Anthropic 2026][A/B]

## 긍정 vs 부정 (균형)
- 긍정: 이너루프 가속 실재(well-scoped 55%, 그린필드편향), 처리량 epics+66%, ROI 양수, 주니어·보일러플레이트 최대이득, 일부기업 인시던트-50%.
- 부정: 시니어·브라운필드 슬로다운(METR), 체감괴리, 품질·인시던트악화, 아우터루프 비용전이(31%), 벤더ROI과장, 스킬위축·채용감소.
- 판정: "AI코딩=생산성↑" 무조건참 아님(B함정회피). 견고명제=증폭기(A).

## tavily: search 6 / extract 4 / crawl 0 / map 0 (모두 start_date 2026-01-01)

## 누락(영향): METR 재설계 최종수치(큼), Faros/DX 원문 방법론(중), DORA ROI 민감도(중), 도구별 ROI비교(작음), 한국데이터(작음)

## 무효화조건: METR 재실험 유의+속도향상 / Faros·DX 후속서 인시던트증가 소멸 / DORA ROI 독립재현 / 주니어채용 반전

## 주의: D2(implementation)·D3(test-selfverify) 메모리와 머지율·false-green·CodeRabbit 일부 중복 — P2는 인시던트·churn·검증부채·ROI·직무구조 축에 집중. DORA ROI보고서는 "brochure" 비판(makemeacto 2026-05) + GitClear "top performer attract not create"(선택효과) 존재 → 정량 ROI 보수 처리.
