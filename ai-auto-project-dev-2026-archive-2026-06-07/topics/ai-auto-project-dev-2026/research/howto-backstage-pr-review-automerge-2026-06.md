# PR 리뷰 + 머지 자동화 — Claude Code 백스테이지 How-To

> 대상: "최소 사람개입 end-to-end 자동개발 환경"에서 **PR 코드리뷰 자동화 + 조건부 auto-merge**를 Claude Code 내장 기능 + gh CLI + GitHub branch protection으로 구현
> 조사일: 2026-06-07 | 시점필터: start_date=2026-01-01 (2026 미만 폐기)
> 선행 Read 완료: gap-cd-deploy-approval-gates(승인게이트·Environments·confidence 라우팅) → **CD/배포는 그 문서가 담당. 본 문서는 그 앞단인 "PR 리뷰→머지"에 집중**
> 신뢰도: A=공식docs/1차, B=업계분석·다중출처, C=단일/커뮤니티
> 범위 메모: 원 조사에서 **"리뷰 없는 PR 머지"는 1순위 안티패턴**이었다. 본 문서는 그 금기를 **의도적 스코프 확장**으로 다시 연다 — 단, "사람 리뷰 제거"가 아니라 "**1차 리뷰어를 Claude Code 멀티에이전트로 대체 + confidence/저위험 조건에서만 auto-merge**"로 재정의한다. 성숙도·정확도 우려보다 **구현 방법**에 초점을 둔다(사용자 우선순위). [2026-06-07 확장조사]

---

## (0) 머리말 + 결론 강도

**판정: 통합 가능 (A)** [2026-06-07 확장조사]

- 리뷰 자동화는 **Claude Code 공식 기능**(`/code-review` 플러그인 / `claude-code-action` / claude.ai Code Review 제품)으로 이미 1차 근거가 존재한다 — confidence scoring·verification 단계로 false-positive를 거른 뒤 PR 인라인 코멘트를 단다.
- 머지 자동화는 Claude Code가 직접 하지 않는다. **리뷰=Claude Code / 머지=gh CLI + GitHub branch protection**으로 책임을 분담한다. `gh pr merge --auto`는 즉시 머지가 아니라 branch protection 조건(필수 CI 통과 + 필수 승인 수 + 최신 base) 충족 시 GitHub가 머지하는 안전한 큐다.
- 따라서 기존 파이프라인의 **사람 리뷰 게이트(게이트3)**를 "자동 리뷰 + 조건부 auto-merge"로 **대체**할 수 있다. 단 안티패턴 회피를 위해 confidence/paths-filter/additions 임계로 저위험만 자동화하고 나머지는 사람에게 남긴다(Stripe 4주 점진 모델).

---

## (1) 리뷰 자동화 경로 4종

| # | 경로 | 실행 위치 | 멀티에이전트/검증 | 결과물 | 신뢰도 |
|---|---|---|---|---|---|
| 1 | `/code-review` 공식 플러그인 (anthropics/claude-code 내장, Boris Cherny) | 로컬/헤드리스 | 다수 서브에이전트 병렬 관점별 감사 + **confidence scoring(기본 임계값 80)** | gh CLI로 PR 인라인 코멘트, `--comment` 옵션 | A |
| 2 | `claude-code-action@v1` (GitHub Actions, `on: pull_request`) | CI | `/code-review` 프롬프트 또는 자유 리뷰 프롬프트 | PR 코멘트 게시 | A |
| 3 | Code Review 제품 (claude.ai admin 활성화) | Anthropic 인프라 | 멀티에이전트 + **verification 단계**로 false-positive 제거 | PR 열림/푸시마다 인라인 코멘트, `@claude review` 수동 트리거 | A |
| 4 | `/ultrareview`(클라우드 딥리뷰) · 자체 서브에이전트 · 헤드리스 한 줄 | 클라우드/로컬 | `/ultrareview`(2026-04 Pro/Max), 자체 9-agent(hamy) | 코멘트 / 표준출력 | B |

[2026-06-07 확장조사]

### (1-1) 경로 1 — `/code-review` 공식 플러그인 [발행일: 2026-05] A
- anthropics/claude-code 레포에 내장된 Anthropic 공식 플러그인(Boris Cherny). 다수 서브에이전트가 **관점별(보안/성능/스타일/로직)로 병렬 감사**한 뒤 **confidence scoring**으로 false-positive를 필터링한다. 기본 임계값은 **80**이며, 임계값/관점은 `commands/code-review.md`에서 조정한다.
- gh CLI를 통해 PR에 인라인 코멘트를 단다. `--comment` 옵션으로 코멘트 게시를 명시한다.
- 출처: code.claude.com/docs/en/code-review, github.com/anthropics/claude-code(code-review 플러그인 README).

### (1-2) 경로 2 — `claude-code-action@v1` [발행일: 2026-05] A
- GitHub Actions에서 `on: pull_request types: [opened, synchronize]` 트리거로 실행한다. 프롬프트에 `"/code-review:code-review <repo>/pull/<num>"`를 넣거나 자유 리뷰 프롬프트를 주면 PR에 리뷰 코멘트를 게시한다.
- 출처: code.claude.com/docs/en/github-actions.

### (1-3) 경로 3 — Code Review 제품(claude.ai admin) [발행일: 2026-05] A
- claude.ai admin에서 활성화하면 **PR 열림/푸시마다** Anthropic 인프라의 멀티에이전트 + **verification 단계**가 돌며 false-positive를 제거한 후 인라인 코멘트를 단다. `@claude review`로 수동 트리거도 가능하다.
- CI에 워크플로를 직접 쓰지 않아도 되는 가장 손쉬운 경로(설정형).

### (1-4) 경로 4 — `/ultrareview` · 자체 서브에이전트 · 헤드리스 [발행일: 2026-04] B
- `/ultrareview`: 클라우드 멀티에이전트 딥리뷰(2026-04, Pro/Max). 무거운 변경에 적합.
- 자체 서브에이전트: hamy의 9-agent 리뷰 서브에이전트처럼 `.claude/agents/*`로 직접 관점을 나눠 구성 가능.
- 헤드리스 한 줄(저비용 CI/사전훅용, Trigger.dev):
```bash
# PR diff를 헤드리스 Claude에 흘려 budget/turn 캡을 건 1회성 리뷰
gh pr diff "$PR" | claude -p --max-turns 3 --max-budget-usd 1.50 "이 diff를 리뷰하라"
```
- 출처: Trigger.dev(헤드리스 패턴), hamy(9-agent).

---

## (2) 머지 자동화 — gh + GitHub 분담

> 핵심 원칙: **리뷰는 코멘트만 단다. 머지는 gh CLI가 승인을 찍고 GitHub branch protection이 안전하게 큐잉한다.** Claude Code가 직접 머지하지 않는다. [2026-06-07 확장조사]

### (2-1) 승인 + auto-merge 큐 [발행일: 2026-05] A
```bash
# 1) 자동 리뷰 통과 후 봇(또는 에이전트 GitHub App)이 승인
gh pr review --approve "$PR_URL"

# 2) auto-merge 큐에 올림 — 즉시 머지가 아니라 protection 조건 충족 시 머지
gh pr merge --auto --squash "$PR_URL"
```
- `--auto`는 **즉시 머지가 아니다.** branch protection 조건(필수 status checks = CI 통과 + 필수 승인 수 + 최신 base)이 충족되는 순간 **GitHub가 자동으로 머지**한다. Stripe/oneuptime/zonca 사례가 일치한다.
- 출처: GitHub Docs(auto-merge), blog.pullnotifier(Stripe), oneuptime, zonca.

### (2-2) 사전 1회 설정 — 이게 없으면 즉시 머지된다 [발행일: 2026-04] A
> ⚠️ **branch protection이 없으면 `--auto`는 안전장치 없이 즉시 머지된다.** 반드시 선행 설정할 것.

1. `Settings > General > Allow auto-merge` **켜기**
2. `Settings > Branches > branch protection rule`
   - **Required status checks** = 우리 CI(테스트/lint/build) 지정
   - **Required approvals** = 1 (자동 리뷰 봇의 `--approve` 1건으로 충족)
   - (권장) Require branches to be up to date before merging
- 출처: GitHub Docs(auto-merge / branch protection).

### (2-3) PR 생성과 동시에 auto-merge 활성화 (savas.me 패턴) [발행일: 2026-03] B
```bash
# 에이전트가 PR을 만들면서 리뷰어 지정 + auto-merge를 바로 켠다.
# CI가 통과하면 별도 수동 머지 단계 없이 머지됨.
gh pr create --title "feat: ..." --body "..." --reviewer @org/reviewers
gh pr merge --auto --squash "$PR_URL"
```
- 에이전트에는 **별도 GitHub App 아이덴티티 부여를 권장**한다(감사 추적·권한 분리·셀프 승인 방지). 사람 계정과 봇 계정을 분리해야 `prevent self-review`·필수 승인 정책이 의미를 갖는다.
- 출처: savas.me(에이전트 GitHub App + auto-merge on).

---

## (3) 조건부 / confidence 게이트

> 안티패턴("리뷰 없는 머지") 회피의 핵심. **저위험만 자동, 나머지는 사람.** [2026-06-07 확장조사]

### (3-1) Stripe 4주 점진 모델 [발행일: 2026-03] B
- 1주차: **docs 전용 PR만** auto-merge
- 2주차: **소형 PR**(additions < 50줄) 추가
- 3~4주차: **승인된(approved) 전부**로 확대
- 출처: blog.pullnotifier(Stripe).

### (3-2) paths-filter + additions 게이트 (저위험 판별) [발행일: 2026-05] B
```yaml
name: auto-review-merge
on:
  pull_request:
    types: [opened, synchronize]
jobs:
  classify:
    runs-on: ubuntu-latest
    outputs:
      low_risk: ${{ steps.gate.outputs.low_risk }}
    steps:
      - uses: actions/checkout@v6
      - uses: dorny/paths-filter@v3
        id: changes
        with:
          filters: |
            docs:
              - 'docs/**'
              - '**/*.md'
      - id: gate
        run: |
          ADDITIONS=$(gh pr view "$PR" --json additions -q .additions)
          # docs 전용이거나 추가 50줄 미만이면 저위험
          if [ "${{ steps.changes.outputs.docs }}" = "true" ] || [ "$ADDITIONS" -lt 50 ]; then
            echo "low_risk=true" >> "$GITHUB_OUTPUT"
          else
            echo "low_risk=false" >> "$GITHUB_OUTPUT"   # → 사람 리뷰로 라우팅
          fi
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          PR: ${{ github.event.pull_request.number }}
```

### (3-3) confidence score를 게이트 변수로 [발행일: 2026-05] B
- `/code-review`의 **confidence score(기본 임계값 80)**를 머지 게이트 변수로 직접 사용 가능하다. 예: confidence ≥ 80 AND low_risk → auto-approve, 그 외 사람 리뷰. (gap-cd-deploy 문서의 `>=0.90 auto_approve / 0.70~0.90 human_review / <0.70 reject` confidence 라우팅과 동일 사상.)

### (3-4) 리뷰 승인 트리거로 머지 [발행일: 2026-05] B
```yaml
# 사람(또는 자동 리뷰 봇)이 approve를 찍으면 그때 auto-merge 큐에 올림
on:
  pull_request_review:
    types: [submitted]
jobs:
  enqueue-merge:
    if: github.event.review.state == 'approved'
    runs-on: ubuntu-latest
    steps:
      - run: gh pr merge --auto --squash "${{ github.event.pull_request.html_url }}"
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```
- `on: pull_request_review` `approved` → `gh pr merge --auto`. branch protection이 최종 안전망.

---

## (4) 우리 파이프라인 통합 — 기존 게이트3 대체

기존 3중 게이트(test + CI + **사람 리뷰**) 중 **게이트3(사람 리뷰)** 을 다음으로 **대체**한다. [2026-06-07 확장조사]

| 단계 | 기존 | 확장(본 문서) |
|---|---|---|
| 게이트1 | 테스트(hook Stop exit2) | 유지 |
| 게이트2 | CI(false-green 차단) | 유지 → **branch protection의 required status checks로 승격** |
| **게이트3** | **사람 리뷰(blind merge 금지)** | **`/code-review` 자동 리뷰 + 조건부 `gh pr review --approve` & `gh pr merge --auto`** |

통합 흐름:
```
PR 생성(에이전트, 전용 GitHub App)
  → /code-review 자동 리뷰(멀티에이전트 + confidence 80, --comment)
  → classify: 저위험(docs 전용 OR additions<50 OR confidence>=80)?
      ├─ 예 → gh pr review --approve → gh pr merge --auto --squash → (CI 통과 시 GitHub 머지)
      └─ 아니오 → 사람 리뷰로 라우팅(게이트3을 사람에게 환원)
  → 머지 후 (배포는 gap-cd-deploy 문서의 CD/승인게이트로 인계)
```

- 전체 확장 파이프라인 위치: `[아이디어] → ① /market-spec → ② /speckit.* (SDD) → ③ hook(Stop exit2)+CI(false-green 차단) → ④ /code-review 자동리뷰 + 조건부 auto-merge → (배포는 후속)`. 본 문서는 **④**를 담당한다.
- 안티패턴 회피 원칙: 자동 머지는 **저위험 + 자동 리뷰 통과 + CI 통과 + branch protection**의 4중 조건이 모두 성립할 때만. 나머지는 사람에게 남긴다.

---

## (5) 단서 / 주의

- **private repo auto-merge 플랜 제약** [발행일: 2026-04] B: `Allow auto-merge`는 public은 전 플랜, **private repo는 GitHub Pro/Team 이상** 필요. 개인 Free private에선 사용 불가 → 수동 머지 또는 marketplace 우회.
- **branch protection 필수** [발행일: 2026-04] A: branch protection 규칙이 없으면 `--auto`는 **안전장치 없이 즉시 머지**된다. required status checks + required approvals를 반드시 선설정할 것(2-2).
- **에이전트 셀프 승인 방지**: 에이전트 봇이 PR 작성과 승인을 동시에 하면 사람 리뷰 대체의 의미가 무너진다. 에이전트는 **별도 GitHub App 아이덴티티**로 분리하고(savas.me), 가능하면 작성자/승인자를 다른 아이덴티티로 둔다.
- **성숙도 단서** [발행일: 2026-05] B: 자동 리뷰의 false-positive는 confidence scoring + verification 단계로 줄이지만 0은 아니다. 본 작업은 성숙도/정확도보다 **구현 가능성**에 초점을 두므로, Stripe식 점진 확대(docs→소형→전체)로 위험을 흡수한다.

---

## (6) 출처

공식(A):
- code.claude.com/docs/en/code-review — `/code-review` confidence scoring, `--comment` [발행일: 2026-05] A
- code.claude.com/docs/en/github-actions — `claude-code-action@v1`, `on: pull_request` [발행일: 2026-05] A
- code.claude.com/docs/en/agent-sdk/slash-commands — 슬래시명령/헤드리스 [발행일: 2026-05] A
- github.com/anthropics/claude-code — code-review 플러그인 README(멀티에이전트 + 임계값 80) [발행일: 2026-05] A
- GitHub Docs — auto-merge / branch protection(required status checks·required approvals) [발행일: 2026-04] A

머지·게이트(B):
- savas.me — 에이전트 GitHub App 아이덴티티 + PR 생성 시 auto-merge on [발행일: 2026-03] B
- blog.pullnotifier — Stripe 4주 점진(docs→소형→approved 전부) [발행일: 2026-03] B
- oneuptime — multi-stage / auto-merge 패턴 [발행일: 2026-01] B
- zonca — gh auto-merge 실사용 일치 [발행일: 2026-02] B
- Trigger.dev — 헤드리스 `gh pr diff | claude -p --max-turns/--max-budget-usd` [발행일: 2026-04] B
- hamy — 자체 9-agent 리뷰 서브에이전트 [발행일: 2026-04] B

---

## (7) tavily 호출 수

- search: 6회 / extract: 1회(4 URL) / crawl: 0회 / map: 0회
- 본 문서는 확장 조사(2026-06-07) 공통 호출분의 Topic2(PR 리뷰→머지) 분담분에 해당.
