# AI 자동개발 "명세→완성" end-to-end 예제 자료 URL (검증, 2026-06-07)

조사 쿼리: spec-kit end-to-end walkthrough / building entire app AI agent tutorial 2026 / Anthropic 2026 Agentic Coding Trends Rakuten
tavily: search 3 / extract 0 (스니펫으로 실재·내용 확인). 모두 start_date=2026-01-01.

## A. 따라하기형 walkthrough (가이드, 사람 체크포인트 있음)
- https://matsen.fhcrc.org/general/2026/02/10/spec-kit-walkthrough.html [2026-02-10, A] Spec Kit 풀 사이클(constitution→specify→plan→tasks→analyze→implement) 실제 프로젝트
- https://dev.to/daveu1983/creating-my-portfolio-website-using-githubs-spec-kit-5g40 [2026-02, B] 포트폴리오 사이트 4사이클 구축
- https://www.scalablepath.com/ai/spec-driven-development-workflow [2026-04-22 갱신, B] trip-planner 예제 specify→plan→tasks→implement→tests
- https://refine.dev/blog/how-to-develop-app-with-ai [2026, B] 아이디어→배포까지 단계별
- https://www.youtube.com/watch?v=a9eR1xsfvHg [2025-09-13 ⚠️2025, B] Den Delimarsky Spec Kit 풀 영상(웹사이트 구축)
- https://codelabs.developers.google.com/sdlc/instructions [2026, A] Google "AI Agent End to End" 워크숍, StoryGen 앱 build+test+deploy(Cloud Run)
- https://github.com/github/spec-kit [2026, A] 공식 repo quickstart

## B. 실사례 케이스 스터디 (벤더, 재현 불가)
- https://resources.anthropic.com/2026-agentic-coding-trends-report [2026, A] (PDF: https://resources.anthropic.com/hubfs/2026%20Agentic%20Coding%20Trends%20Report.pdf) Rakuten/CRED/TELUS/Zapier, 새 SDLC 다이어그램
- https://claude.com/customers/rakuten-qa [2026, A] Rakuten 7h 자율, 기능납기 24일→5일, 99.9%
- https://huggingface.co/blog/Svngoku/agentic-coding-trends-2026 [2026, B] 위 리포트를 아키텍처/CI-CD 구현 가이드로 변환
- https://www.augmentcode.com/tools/best-spec-driven-development-tools [2026, B] Spec Kit 실측: 명세 90분+구현 35분, 리뷰가 진짜 비용

## ⚠️ 비판적 결론
"완전 무인(zero-human) start-to-finish 재현 가능 공개 예제"는 사실상 없음.
- Anthropic 리포트 自인용: "Autonomous doesn't yet mean unsupervised — 개발자가 60% 작업에 AI 쓰나 완전위임은 0-20%"
- Rakuten 성공은 "정확한 reference implementation으로 검증 가능했기에" 가능 (pathmode.io); 일반 제품 작업엔 그 luxury 없음
- 따라서 예제는 (A)사람 체크포인트 있는 가이드 또는 (B)제한된 스코프 벤더 케이스뿐
