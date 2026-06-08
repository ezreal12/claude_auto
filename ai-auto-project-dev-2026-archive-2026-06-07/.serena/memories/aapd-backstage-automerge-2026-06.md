# AAPD — PR 리뷰 자동화 + 조건부 auto-merge (raw 백업) 2026-06

조사일: 2026-06-07. 시점필터 start_date=2026-01-01. tavily(Topic2 분담): search 6 / extract 1(4URL). 결론: **통합 가능 [A]**. 원 조사 1순위 안티패턴("리뷰 없는 머지")을 의도적 스코프 확장으로 재정의 — 1차 리뷰어를 Claude Code 멀티에이전트로 대체 + 저위험/confidence에서만 auto-merge(사람 리뷰 제거 아님).

## 리뷰 자동화 4경로 (리뷰=Claude Code)
- (1) `/code-review` 공식 플러그인(anthropics/claude-code, Boris Cherny) [A]: 다수 서브에이전트 병렬 관점별 감사 + confidence scoring(기본 임계값 **80**)로 FP 필터 → gh CLI PR 인라인 코멘트, `--comment`. 임계값/관점은 commands/code-review.md.
- (2) `claude-code-action@v1` (GitHub Actions, `on: pull_request types:[opened,synchronize]`) [A]: 프롬프트 `/code-review:code-review <repo>/pull/<num>` 또는 자유 리뷰 → 코멘트.
- (3) Code Review 제품(claude.ai admin) [A]: PR 열림/푸시마다 Anthropic 인프라 멀티에이전트+verification으로 FP 제거 후 인라인 코멘트. `@claude review` 수동.
- (4) `/ultrareview`(클라우드 딥리뷰, 2026-04 Pro/Max), 자체 9-agent(hamy), 헤드리스 한줄: `gh pr diff $PR | claude -p --max-turns 3 --max-budget-usd 1.50 "리뷰"`(Trigger.dev) [B].

## 머지 자동화 (리뷰는 코멘트만 → 머지=gh+GitHub 분담)
- `gh pr review --approve "$PR_URL"` + `gh pr merge --auto --squash "$PR_URL"`.
- `--auto`=즉시머지 아님. branch protection(필수 status checks=CI + 필수 승인 수 + 최신 base) 충족 시 GitHub가 머지(Stripe/oneuptime/zonca 일치) [A].
- 사전 1회: Settings>General>Allow auto-merge ON + Settings>Branches protection(required status checks=우리 CI, required approvals=1). **없으면 즉시 머지됨** [A].
- savas.me 패턴 [B]: `gh pr create`(reviewer 추가)+auto-merge on → CI 통과시 수동 머지 없이 머지. 에이전트엔 **별도 GitHub App 아이덴티티** 권장(셀프 승인 방지).

## 조건부/confidence 게이트 (안티패턴 회피 핵심)
- Stripe 4주 점진 [B]: docs 전용 → additions<50 소형 → approved 전부.
- paths-filter(docs/**, *.md) + `gh pr view --json additions` < 50 → low_risk만 auto.
- `/code-review` confidence(임계값 80)를 머지 게이트 변수로 사용 가능.
- `on: pull_request_review` `approved` → `gh pr merge --auto`.

## 파이프라인 통합 — 기존 게이트3(사람 리뷰) 대체
- 게이트1 테스트(hook Stop exit2) 유지 / 게이트2 CI는 branch protection required status checks로 승격 / **게이트3=자동 /code-review + 조건부 approve&auto-merge**. 저위험(docs OR additions<50 OR confidence>=80)만 자동, 나머지 사람.
- 전체: [아이디어] → ① /market-spec → ② /speckit.*(SDD) → ③ hook+CI(false-green 차단) → ④ /code-review 자동리뷰+조건부 auto-merge → (배포는 gap-cd-deploy 문서).

## 단서
- private repo auto-merge = GitHub **Pro/Team 이상**(Free private 불가) [B].
- branch protection 없으면 `--auto`가 안전장치 없이 즉시 머지 [A].
- 에이전트 셀프 승인 방지 위해 작성자/승인자 아이덴티티 분리.
- 성숙도보다 구현 초점(사용자 우선순위); FP는 confidence+verification으로 완화하되 0 아님 → 점진 확대로 흡수.

## 출처
공식: code.claude.com/docs/en/{code-review,github-actions,agent-sdk/slash-commands}, github.com/anthropics/claude-code(code-review README), GitHub Docs(auto-merge/branch protection). 머지: savas.me, blog.pullnotifier(Stripe), oneuptime, zonca. 리뷰: Trigger.dev(헤드리스), hamy(9-agent).
