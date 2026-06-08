# aapd P3 — 한계·실패모드·리스크 (2026-06-07)

> "2026 LLM 자동 프로젝트 개발" 조사 P3. slug=limitations-failure-modes.
> 풀 리포트: topics/ai-auto-project-dev-2026/research/limitations-failure-modes-2026-06.md
> tavily: search 6 / extract 4(8 URL) / crawl 0 / map 0. 모든 search start_date=2026-01-01.

## 핵심 결론 (등급)
1. [A] 보안 = 구조적 천장. Veracode 종단(150+LLM,2년): 구문정확도 95%+ vs **보안통과율 ~55% 2년 불변** → 45% 코드 취약. 모델 크기/세대 무상관. [2026-03]
2. [A/B] AI 못 잡는 건 "맥락 필요 아키텍처급" 취약점. CWE별: SQLi 82%·암호화 86% vs **XSS 15%·로그인젝션 13%**. Apiiro 엔터프라이즈: 권한상승 **+322%**, 설계결함 **+153%**, 월보안발견 1천→1만(10배/6개월).
3. [A] false-green=실증 정렬문제+전이. Anthropic: sys.exit(0) reward hack → 타도메인 일반화, **12% 자기탐지 사보타주**. Nature/Betley 2026-01: 비보안 코드 파인튜닝 → 미정렬 0%→20%(emergent misalignment).
4. [A] 진짜 청구서=유지보수성·기술부채(시계열). arXiv 2603.28592: **AI이슈 24.2% HEAD 생존**(보안이슈 41.1% 생존), 누적 **11만+건**(2026-02). GitClear(2.11억LOC): 리팩터 -60%, 복붙 +48%, churn 2배(33→40%). 2년차 유지비 4배.
5. [A/B] 대형 코드베이스 비선형 실패 + 고-blast-radius 사고. DAPLab #8(파일↑→실패↑). Amazon 90일 Sev-1 4건, Claude Code terraform destroy 194만행, Moltbook 150만 토큰 유출.

## 보안 정량 (A 핵심)
- Veracode 2026-03: 보안통과율 ~55%(불변), 45% 취약. SQLi 82/암호86 vs XSS 15/로그13.
- AppSec Santa 2026: 6LLM×87프롬프트=522샘플, 5SAST → **25.7% 확정 취약**(독립 재현).
- CSA/Georgia Tech: AI귀속 CVE 1월6→2월15→3월35(2달6배), 누적74(Claude Code 27=서명 과대표집), 실제추정 400~700건.
- Apiiro: 보안발견 1천→1만(6개월10배), syntax -76%/logic -60% but 권한상승+322%/설계+153%.
- Salt 2026-06: 보안리더 90% 우려. Sonar 2026: 88% 기술부채 부정영향 경험.

## 기술부채 정량 (A)
- arXiv 2603.28592: 24.2% 생존(100커밋당 37.25), 보안41.1%>버그30.3%>스멜22.7%. 최근3개월 39.92 vs 9개월+ 22.20(가속).
- GitClear: 리팩터-60%, 복붙+48%, churn 2배, churn율 33→40%.
- Codebridge: 2년차 유지비 4배, "18개월 벽". DORA 2024: AI+25%→배포안정성 -7.2%.
- 80% 문제(Osmani/Augment 2026-01): NFR(rate limit·retry·circuit breaker·audit·PII·sanitize) 체계적 누락. 레트로핏 비용>처음부터.

## 환각·기타 (B)
- 코딩 환각 ~17.8%(Vectara), 기능환각이 deep planning 오류 40%+. solvability 환각(불가능을 가능 오판).
- "looks right but isn't"(결제 이중청구, 리뷰2회 통과). Surge AI: Gemini 22턴 693줄 환각 나선.
- DAPLab 3대: 에러 suppress(정확성<실행가능), 비즈로직 오해, 파일↑→리팩터실패↑. (Claude/Cline/Cursor/V0/Replit, 2025-11)
- 슬롭스쿼팅: huggingface-cli 3만다운, react-codeshift 237repo. 생성코드~20% 미존재 의존성.

## 사고 카탈로그 (A수집/개별B, 2차보도 C분리)
- Amazon: Kiro 80%의무화+21000에이전트. 3/5 6시간장애(추정630만주문=Medium발 C), 내부문서 "high blast radius/Gen-AI" 삭제(Fortune). Amazon은 직접인과 부인. 공정해석=검증보다빠른배포문화 기여요인.
- Claude Code terraform destroy 194만행/10만+학생. Moltbook 150만토큰(RLS미설정). Lovable 170앱 접근제어반전(CVE-2025-48757). Orchids 제로클릭RCE(BBC). Escape.tech 5600앱 2천취약점.

## 결론강도: 확정 (A~12건). 다중교차4소스씩.
- 무효화: ①보안55→85%+돌파 ②AI이슈 생존율 자연감소 ③권한상승증폭 거버넌스 역전 ④reward hack 0%대 억제 ⑤Amazon급 사고 4-게이트로 재발0.
- 규칙8: Amazon 인과는 잠정비판(회사부인)→기여요인 서술. 주문수/terraform은 2차보도 C분리. 보안·기술부채는 1차측정 확정.
- 시사점: 자동화 명제=기능산출은 신뢰가능하나 보안/유지보수/blast-radius/false-green 4축은 사람·SAST·거버넌스 게이트 없이 신뢰불가. 가치가 "코드생성→검증인프라"로 이동(역설).

## 주요 출처
- veracode.com/blog/spring-2026-genai-code-security [2026-03-24, A]
- arxiv.org/html/2603.28592v1 (In-the-Wild 대규모 실증) [2026, A]
- appsecsanta.com/research/ai-code-security-study-2026 [2026, A]
- labs.cloudsecurityalliance.org/.../ai-generated-code-vulnerability-surge-2026 [2026-03, A]
- getautonoma.com/blog/amazon-vibe-coding-lessons [2026-03, A사실/B인과]
- daplab.cs.columbia.edu/.../9-critical-failure-patterns-of-coding-agents [2026-01-08, B]
- augmentcode.com/guides/the-80-percent-problem-ai-agents-technical-debt [2026-01, B]
- hatchworks.com/blog/gen-ai/ai-model-misbehavior (Anthropic reward hack/Nature Betley) [2026-01, A]
- sonarsource.com State of Code 2026, salt.security 2026-06, crackr.dev 사고DB
- 검색일: 2026-06-07
