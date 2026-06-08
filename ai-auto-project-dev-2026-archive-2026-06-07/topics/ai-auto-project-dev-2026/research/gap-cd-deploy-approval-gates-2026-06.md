# 배포(CD) 자동화 & 사람 승인 게이트 — 충분성 감사

> 대상: "최소 사람개입 end-to-end 자동개발 환경"의 배포(CD)와 승인게이트 자료 충분성
> 조사일: 2026-06-07 | 시점필터: start_date=2026-01-01 (2026 미만 폐기, 단 plan-mode 원리 설명 1건은 2025-12 보조인용)
> 선행 Read 완료: howto-automation-glue-ci-parallel(CI/hook/headless), howto-claude-code-automation(hooks/권한), 02-구현-플레이북 → **CI(테스트)는 이미 다룸. 본 문서는 CD+승인게이트 집중**
> 신뢰도: A=공식docs/1차, B=업계분석·다중출처, C=단일/커뮤니티

---

## Q1. 에이전트/CI 주도 배포 자동화 (Cloud Run/Vercel/Fly.io/AWS) + IaC

**판정: 가능** (IaC apply 부분은 **부분**)

근거(배포):
- 배포 자동화 3티어 분류 [2026, B] — Tier1 Assisted(GitHub Actions+Cloud Run, full YAML+IAM), Tier2 AI-Automated(Vercel/Netlify/Railway/Render: push하면 deploy, env/port 초기설정만 수동), Tier3 Agentic(에이전트가 repo 읽고 stack 추론·자동배포). https://kuberns.com/blogs/best-ai-tools-to-deploy-apps-to-cloud
- 플랫폼별 적합 매트릭스(Vercel=프론트/Next, Railway=풀스택MVP, Render=백엔드, Fly.io=글로벌컨테이너, Cloud Run/App Runner=클라우드네이티브) [2026-05-23, B]. https://clankercloud.ai/blog/best-paas-for-developers-2026-devops-ide
- `fly mcp server`로 Claude/Cursor 등 에이전트가 fly.io 직접 조작; `fly launch --from <repo>` 자동설정 [2026, B]. https://community.fly.io/t/fly-ios-deployment-agent-to-deploy-existing-oss-projects/25558
- Fly.io GitHub Actions CD(push main=prod, 브랜치=preview), `superfly/flyctl-actions`, `args: "deploy -c fly.production.toml"` [B]. https://community.fly.io/t/automate-preview-deployments-similar-to-vercel/3188
- GitHub Copilot Coding Agent는 GitHub Actions 안에서 native 실행; Claude Code/Codex CLI는 자체 인프라 실행 [2026-03, B]. https://blaxel.ai/blog/best-ai-agents
- Google "AI Agent End to End" 워크숍: build+test+deploy(Cloud Run) [A]. https://codelabs.developers.google.com/sdlc/instructions

근거(IaC Terraform 자동생성·적용):
- IaC-first 에이전틱 워크플로 7단계: 요청분석→Terraform/Pulumi/Crossplane 생성→feature branch 커밋→CI(policy+cost+compliance)→**human 또는 approval agent 리뷰**→merge→**CD가 terraform apply**→endpoint 리포트 [2025-11 게시·2026 예측, B]. https://www.firefly.ai/blog/2026-predictions-ai-wont-kill-iac-it-will-make-it-non-negotiable
- Terraform MCP server가 에이전트에 공식 provider docs/schema/policy 제공("HCL은 어셈블리어, 에이전트가 자연어→HCL 컴파일") [2026, B]. https://wcollins.io/posts/2026/ai-through-iac-not-instead-of-it
- PR마다 Terrascan 스캔→AI(Gemini)가 Approve/Approve-with-changes/Reject 판정(ECS+Lambda+ALB) [B]. https://dev.to/aws-builders/how-i-built-an-ai-terraform-review-agent-on-serverless-aws-43hc
- Firefly Runners: PR시 자동 terraform plan, **merge 후 자동 terraform apply** [B]. https://www.firefly.ai/academy/terraform-ai
- kagent로 프롬프트→Terraform 생성→PR [B]. https://circleci.com/blog/automating-infrastructure-as-code-changes-with-an-ai-agent

> IaC가 "부분"인 이유: 생성·plan·PR은 성숙했으나 `terraform apply`(실제 적용)는 거의 항상 human/approval-agent 게이트 뒤에 둠. "에이전트 완전 자율 apply"는 2026 권고에서 권장되지 않음(Q4 안전장치 참조).

---

## Q2. 사람 승인 게이트 메커니즘 (핵심)

**판정: 가능** (private repo native 강제는 Enterprise 제약 → 부분)

### (a) GitHub Environments protection rules — 1차 검증 [A, 공식 docs]
https://docs.github.com/en/actions/managing-workflow-runs-and-deployments/managing-deployments/managing-environments-for-deployment
- **Required reviewers**: 최대 **6명/팀**, **단 1명만 승인하면 진행**(최소 N명 강제는 native 불가).
- **Prevent self-review**: 워크플로를 트리거한 사람은 승인 불가(보안 강화).
- **Wait timer**: 분 단위. **타이머는 모든 필수승인 완료 후 시작**.
- Branch/Tag 제한 + Environment secrets(룰 통과 후에만 접근 가능).
- 승인 대기 job = "Waiting" 상태, **30일 미승인시 워크플로 자동취소**. "Start all waiting jobs"로 bypass 가능 [A]. https://docs.github.com/actions/managing-workflow-runs/reviewing-deployments
- ⚠️ **플랜 제약**: public repo는 전 플랜 가능. **private repo의 required reviewers/wait timer는 GitHub Enterprise 필요**(Pro/Team은 secret/branch만). 소규모팀 불만 다수 [2026-04, B]. https://github.com/orgs/community/discussions/30156
- required reviewers는 **job 레벨**(workflow 레벨 승인은 없음 → 여러 job이면 중복승인) [B]. https://github.com/orgs/community/discussions/88692

### (b) Marketplace action 대안 (private repo / 세밀제어) [B]
- `trstringer/manual-approval@v1`: GitHub Issue로 승인. `approvers`, **`minimum-approvals`(강제 가능)**, `exclude-workflow-initiator-as-approver`, `fail-on-denial`. Environments와 달리 **private repo 무료 + 최소승인자 수 강제 가능**. https://github.com/marketplace/actions/manual-workflow-approval

### (c) workflow_dispatch (수동 트리거 게이트)
- 사람이 직접 시작하는 가장 단순한 게이트. 개별 job 승인 패턴으로도 언급 [2026-02, B]. https://github.com/orgs/community/discussions/186436

### (d) Claude plan-mode ExitPlanMode (코드 생성 전 게이트) [B]
- ExitPlanMode는 공식 툴. plan 모드 = read-only(Read/Glob/Grep/WebFetch/WebSearch/Task만; Edit/Write/Bash mutate 차단). ExitPlanMode가 plan 제시 → user approve/reject. https://hidekazu-konishi.com/entry/claude_code_features_settings_reference_2026.html
- 원리: 프롬프트 강화로 동작("MUST NOT make edits...supercedes any other instructions") [2025-12 보조, B]. https://lucumr.pocoo.org/2025/12/17/what-is-plan-mode
- 비동기 승인: `--channels`로 승인 프롬프트를 폰으로 relay, Auto mode(93% 자동승인+위험만 차단) [2026-03, B]. https://www.builder.io/blog/claude-code-updates

### (e) PR required review
- 기존 메모리 3중게이트(test+CI+사람리뷰)와 일치 — blind merge 금지.

### (f) PR 리뷰 자동화 — /code-review 플러그인 + GitHub Actions [2026-06-07 확장조사, A]

> **범위 확장 취지**: 원 조사는 PR 리뷰를 "사람이 수행" 전제로 기술했으나, 사용자 우선순위에 따라 **리뷰 자체를 자동화**하는 경로를 명시적으로 통합한다.

#### 리뷰 자동화 경로 (4가지)

**(1) /code-review 공식 플러그인** [A, Anthropic 공식 — anthropics/claude-code 레포 내장; Boris Cherny]
- 다수 서브에이전트를 병렬 실행하여 관점별(정확성·보안·성능 등) 감사 수행.
- confidence scoring(기본 임계값 80)으로 false-positive 필터링.
- `--comment` 옵션으로 `gh` CLI를 통해 PR 인라인 코멘트 자동 게시, `--fix`로 발견사항 즉시 적용.
- 임계값·감사 관점은 `.claude/commands/code-review.md`에서 커스터마이즈 가능.
- 헤드리스 단일 명령 예시: `gh pr diff $PR | claude -p --max-turns 3 --max-budget-usd 1.50 "리뷰"` (Trigger.dev 패턴 [B]).

**(2) claude-code-action@v1 (GitHub Actions 공식 통합)** [A, Anthropic 공식 docs — code.claude.com/docs/en/github-actions]
```yaml
on:
  pull_request:
    types: [opened, synchronize]
jobs:
  auto-review:
    runs-on: ubuntu-latest
    steps:
      - uses: anthropics/claude-code-action@v1
        with:
          prompt: "/code-review:code-review ${{ github.repository }}/pull/${{ github.event.number }}"
          github_token: ${{ secrets.GITHUB_TOKEN }}
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
```
PR 열림/푸시마다 자동 트리거 → Claude가 인라인 코멘트 게시. `@claude review`로 수동 재트리거 가능.

**(3) Claude Code Review 제품 (claude.ai admin)** [A, Anthropic 공식 docs — code.claude.com/docs/en/code-review]
- PR 열림·푸시마다 Anthropic 인프라 멀티에이전트가 verification 단계(false-positive 제거) 포함 실행.
- 별도 설치 없이 claude.ai admin에서 활성화. `@claude review` 수동 트리거 지원.

**(4) /ultrareview · 자체 서브에이전트 구성** [B, 커뮤니티 실사례]
- `/ultrareview`: 클라우드 멀티에이전트 딥리뷰 (2026-04, Pro/Max 플랜) [발행일: 2026-04].
- 9-agent 커스텀 서브에이전트 구성(hamy 패턴): 역할별 에이전트가 병렬 리뷰 후 종합 판정.

#### 리뷰 자동화 신뢰도 요약

| 경로 | 신뢰도 | 비용 | 특징 |
|---|---|---|---|
| /code-review 플러그인 | A | API 토큰 소비 | 로컬/헤드리스, 임계값 조정 가능 |
| claude-code-action@v1 | A | API 토큰 소비 | GitHub Actions 트리거, 인라인 코멘트 |
| claude.ai admin Code Review | A | 플랜 포함 | 별도 설정 최소, 멀티에이전트+verification |
| /ultrareview | B | Pro/Max 플랜 | 딥리뷰, 2026-04 이후 |

### (g) 머지 자동화 — gh pr review --approve + gh pr merge --auto [2026-06-07 확장조사, A/B]

> **범위 확장 취지**: 기존 "(e) PR required review"는 사람이 직접 머지하는 것을 전제했으나, 리뷰 통과 후 **머지 단계까지 무인화**하는 경로를 통합한다.

#### 핵심 명령 패턴

```bash
# 에이전트(또는 Actions)가 리뷰 통과 후 실행
gh pr review --approve "$PR_URL"
gh pr merge --auto --squash "$PR_URL"
```

- `--auto` = **즉시 머지 아님**. branch protection 조건(필수 status checks 통과 + 필수 승인 수 + 최신 base) 충족 시 GitHub가 자동 머지 [A, GitHub Docs auto-merge].
- **사전 1회 설정 필수**: repo Settings > General > "Allow auto-merge" 활성화 + Settings > Branches > branch protection(required status checks=CI 워크플로, required approvals=1 이상) 설정. 없으면 안전장치 없이 즉시 머지됨.
- ⚠️ **private repo auto-merge는 GitHub Pro/Team 이상** 필요 [A, GitHub Docs]. Free 플랜 private repo 불가.

#### confidence/위험도 기반 라우팅 (저위험 auto, 중위험 사람) [B]

| 위험도 | 조건 예시 | 처리 |
|---|---|---|
| 저위험 | docs 전용(paths-filter), additions < 50줄 | `/code-review` 통과 → `gh pr review --approve` + `gh pr merge --auto` |
| 중위험 | confidence 0.70~0.90 | 사람 리뷰 요청(environment: requires-approval 게이트) |
| 고위험 | confidence < 0.70, 보안 관련 파일 변경 | 자동 reject 또는 차단 |

- Stripe 적용 사례: docs→소형 PR→승인된 전부 순으로 4주 점진 확대 [B, blog.pullnotifier — 발행일: 2026-01].
- GitHub Actions 트리거: `on: pull_request_review: types: [submitted]` + `if: review.state == 'approved'` → `gh pr merge --auto` [B, savas.me — 발행일: 2026-01].
- 에이전트에 별도 GitHub App 아이덴티티 부여 권장(사람 계정과 구분, 감사 추적) [B, savas.me].

가이드용 YAML (공식 Environments 패턴):
```yaml
name: Deploy
on:
  push:
    branches: [main]
jobs:
  deploy-staging:
    runs-on: ubuntu-latest
    environment: staging          # 게이트 없음 → 자동
    steps:
      - uses: actions/checkout@v6
      - run: ./deploy.sh staging
  deploy-production:
    runs-on: ubuntu-latest
    needs: deploy-staging
    environment:
      name: production            # ← 여기에 사람 게이트
      url: https://app.example.com
    steps:
      - uses: actions/checkout@v6
      - run: ./deploy.sh production
```
UI 설정: Settings > Environments > production > Required reviewers(✓, 최대6명, Prevent self-review ✓) / Wait timer(분).

---

## Q3. 승인 게이트 배치 전략 — 어디에 최소로?

**판정: 가능** (2026 권고 일관)

근거:
- **자율도 4단계 모델** [2026-04-22, B]. https://www.deployhq.com/blog/agentic-workflows-explained-ai-agents-cicd-pipelines

  | Level | 에이전트 | 사람 | 적합 |
  |---|---|---|---|
  | Assist | 코멘트 제안 | 리뷰+구현+배포 | 복잡/보안민감 |
  | **Draft** | PR 생성 | 리뷰+merge | **대부분 팀의 올바른 기본값** |
  | Auto-merge | PR+CI통과시 merge | 모니터링 | 저위험 |
  | Autonomous | 전체 자동 | 가드레일+사후리뷰 | 내부툴/비프로덕션 |

  권고: Draft에서 시작 → task type별 신뢰 쌓이면 Auto-merge. "human stays in loop where it matters: reviewing code, approving merges, deciding what gets deployed."
- AWS Prescriptive Guidance(agentic serverless) [A, AWS공식]: build→test→**Manual/auto approval(cost impact+체크리스트 리뷰)**→deploy→post-deploy smoke test→monitor. 승인 게이트 **배포 직전 1곳** 명시. https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-serverless/cicd-and-automation.html
- confidence 기반 라우팅: `>=0.90 auto_approve / 0.70~0.90 human_review / <0.70 reject` — 사람 게이트를 **중간 신뢰도에만** [B]. https://alexlavaee.me/blog/agent-operated-cicd-pipelines

**정석(종합):** end-to-end에서 사람 게이트 **2곳**
1. **plan/PR 승인** — 코드 생성 후 merge 전 (Claude ExitPlanMode 또는 PR required review)
2. **프로덕션 배포 직전** — Environments required reviewer

staging은 게이트 없이 자동. 신뢰가 쌓인 저위험 task는 (1)을 confidence 기반 auto-approve로 완화. → "최소개입" = 입구(계획 승인) + 출구(프로덕션 승인) 2-게이트.

### 리뷰·머지 게이트 자체의 자동화 — 무인화 확장 경로 [2026-06-07 확장조사, A/B]

> **범위 확장 취지**: 위 "2곳" 게이트 중 **(1) plan/PR 승인 게이트를 에이전트가 직접 수행**하도록 확장하는 전략. "사람 리뷰"를 `/code-review` 플러그인이 대체하고, 머지는 `gh pr merge --auto`가 수행(branch protection 조건 충족 전제).

#### 자동화 파이프라인 (PR 생성 이후)

```
[에이전트 PR 생성]
    → (A) GitHub Actions claude-code-action@v1 트리거
         → /code-review 멀티에이전트 실행 (confidence 산출)
    → (B) confidence 라우팅:
         confidence ≥ 0.90 AND 저위험(docs/additions<50)
             → gh pr review --approve + gh pr merge --auto
         confidence 0.70~0.90 (중위험)
             → environment: requires-approval (사람 게이트 유지)
         confidence < 0.70 (고위험)
             → 자동 reject / 수동 개입 필수
    → (C) branch protection 조건 충족 시 GitHub 자동 머지 실행
```

#### 전제 조건 체크리스트

- [ ] repo Settings > General > "Allow auto-merge" 활성화 (private repo: GitHub Pro/Team 이상 필수)
- [ ] branch protection: required status checks(CI), required approvals ≥ 1 설정
- [ ] `ANTHROPIC_API_KEY` + `GITHUB_TOKEN` secrets 등록
- [ ] 에이전트에 별도 GitHub App 아이덴티티 부여 (감사 추적용)

#### 자율도 모델과의 매핑 (Q3 4단계 모델 확장)

| Level | 리뷰 수행자 | 머지 수행자 | 적합 상황 |
|---|---|---|---|
| Draft | 사람 | 사람 | 초기/보안민감 |
| **Auto-review** | **/code-review 에이전트** | **사람** | **리뷰 자동화 시작점** |
| **Auto-merge(조건부)** | **/code-review 에이전트** | **gh pr merge --auto** | **저위험·docs·소형 PR** |
| Autonomous | 에이전트 | 에이전트 | 내부툴/비프로덕션 |

출처: Q2 (f)(g) 항목, code.claude.com/docs/en/github-actions [A], GitHub Docs auto-merge [A], savas.me [B, 발행일: 2026-01], blog.pullnotifier(Stripe) [B, 발행일: 2026-01].

---

## Q4. 안전장치 (롤백 / 카나리 / 시크릿 / 비용 가드)

**판정: 가능** (GitHub Actions 자체 자동롤백만 부분)

- **카나리**: 5%→25%→50%→100%, 10~15분 메트릭 모니터링 → 2026 best balance. health endpoint 기반 자동롤백 [2026, B]. https://medium.com/@krishnafattepurkar/building-a-production-ready-ci-cd-pipeline-the-complete-2026-guide-b3d6a661ecd8
- **CD 요건**: merge시 자동배포, rollout(rolling/blue-green/canary), traffic shifting N%, **health-check 실패시 자동롤백**. Harness=AI canary verification(Datadog/Prometheus 비교 자동 promote/rollback) [2026, B]. https://blog.railway.com/p/best-continuous-deployment-tools-2026
- **자동롤백 한계**: GitHub Actions에 native 자동롤백 없음 → custom step/script 필요. RevertProof(OSS)로 merge 전 "revert 가능성" 사전검증 [2026-06-01, B]. https://github.com/orgs/community/discussions/175488
- **시크릿**: GitHub Secrets(암호화 at rest, never logged), Environment secrets(룰 통과 후 접근), OIDC 클라우드 인증(awesome-copilot best-practice) [A/B].
- **비용 가드(에이전트 특화·핵심)**: 에이전트가 하루 수십 커밋 → 매 푸시 빌드/preview/prod 비용 폭발. 대책: Vercel "Cancel previous deployments"(동일 브랜치 새 커밋시 이전빌드 취소), Vercel API 큐 체크, Fly.io/Railway 고정 compute(50빌드/일엔 더 저렴), self-hosted runner [2026, B]. https://www.mindstudio.ai/blog/managing-deployment-costs-ai-coding-agents
- **머신스피드 사고 방지**: "machine-speed mistakes need machine-speed containment" — 초단위 파괴호출은 사후 모니터링으론 못 막음. 아키텍처 내장 필수: 분리된 환경, 파괴호출 견디는 백업, 협상없이 롤백 가능한 canonical state. governance=Policy-as-Code [2026, B]. https://upsun.com/blog/infrastructure-for-ai-agents
- GitHub Actions 가격: $0.004/min(2026-01 변경), private 무료할당 Free 2000/Pro·Team 3000/Ent 50000 min [2026-03, B]. https://tech-insider.org/github-actions-ci-cd-pipeline-tutorial-2026

---

## Q5. 승인게이트 포함 end-to-end 공개 예제 (YAML repo/튜토리얼 URL)

**판정: 가능** (다수 공개)

- **전체 e2e 튜토리얼**: lint→test→Docker build(multi-platform+image signing)→staging→**프로덕션 human approval gate**→알림. Node.js Express 실앱, ghcr.io, SSH 배포. 단계별 YAML [2026-03-24, B]. https://tech-insider.org/github-actions-ci-cd-pipeline-tutorial-2026
- **GitHub 공식 instruction** (53KB): workflow구조/secret/caching/matrix/deploy strategy/OIDC [A]. https://github.com/github/awesome-copilot/blob/main/instructions/github-actions-ci-cd-best-practices.instructions.md
- **에이전트 운영 CI/CD 전체 YAML**: analysis matrix→decision→auto-approve/human-review(`environment: requires-approval`)/security-block + reusable agent-module.yml [B]. https://alexlavaee.me/blog/agent-operated-cicd-pipelines
- **multi-stage YAML**(build→deploy-dev→deploy-prod)+환경 문서화 템플릿 [2026-01-25, B]. https://oneuptime.com/blog/post/2026-01-25-github-actions-environment-protection-rules/view
- test→build→deploy(`environment: production` 승인) 완전 YAML [2026, B]. https://devactivity.com/insights/enhancing-cicd-manual-approval-for-github-actions-jobs-with-software-development-productivity-tools
- Google 워크숍 build+test+deploy Cloud Run [A]. https://codelabs.developers.google.com/sdlc/instructions

가이드용 — 에이전트 confidence 게이트(alexlavaee 패턴 단순화):
```yaml
jobs:
  decision:
    runs-on: ubuntu-latest
    outputs:
      action: ${{ steps.decide.outputs.action }}
    steps:
      - id: decide
        run: |
          # CONFIDENCE = 에이전트 자기평가 점수
          if (( $(echo "$CONFIDENCE >= 0.90" | bc -l) )); then
            echo "action=auto_approve" >> $GITHUB_OUTPUT
          elif (( $(echo "$CONFIDENCE >= 0.70" | bc -l) )); then
            echo "action=human_review" >> $GITHUB_OUTPUT
          else
            echo "action=reject" >> $GITHUB_OUTPUT
          fi
  human-review:
    needs: decision
    if: needs.decision.outputs.action == 'human_review'
    runs-on: ubuntu-latest
    environment: requires-approval   # ← 사람 게이트(중간 신뢰도만)
    steps:
      - run: echo "Awaiting human approval"
```

---

## 충분성 소결론

**충분 (배포 CD + 승인게이트 영역).** 기존 메모리가 CI/테스트/hook까지만 다루고 비워둔 **CD 배포·승인게이트 공백이 이번 조사로 메워짐**. Q1~Q5 핵심 모두 "가능"이며, 공식 docs(GitHub Environments, AWS Prescriptive Guidance, GitHub awesome-copilot) 1차 근거와 다수의 2026 e2e YAML 예제를 확보.

- **확정 결론**: 승인게이트 메커니즘(Environments/marketplace action/workflow_dispatch/ExitPlanMode/PR review)·배치 정석(plan 승인 + 배포 전 승인 2-게이트)·전체 e2e 예제는 자료 충분, 그대로 문서화 가능.
- **부분(주의 필요)**:
  1. **IaC `terraform apply` 자율화** — 생성/plan/PR은 성숙, apply는 게이트 권장(완전 자율 apply 비권장).
  2. **GitHub Actions native 자동롤백 부재** — custom script 또는 PaaS(Railway/Argo/Harness)·canary 의존.
  3. **private repo Enterprise 제약** — required reviewers/wait timer가 private에선 Enterprise 필요. 소규모/1인은 `trstringer/manual-approval` 등 marketplace action 우회 권장(이 제약은 문서에 반드시 명시).
  4. **[2026-06-07 확장조사] PR 리뷰·머지 자동화** — `/code-review` 플러그인(멀티에이전트+confidence)으로 리뷰 자동화 가능(A급), `gh pr review --approve` + `gh pr merge --auto`로 머지까지 무인화 가능(branch protection 전제). 단 **private repo auto-merge는 GitHub Pro/Team 이상** 필요. 완전 무인화는 confidence/위험도 라우팅으로 저위험 PR에만 적용 권장.

## 확보 못한 것 (영향도)
- private repo에서 Enterprise 없이 native `minimum-approvals` 강제하는 방법 — **없음**(marketplace action 우회만). 영향: 중간(1인 인디 타겟이면 명시 필수).
- 단일 코딩에이전트(예: Claude Code)가 ExitPlanMode 승인 → GitHub Actions 프로덕션 배포까지 잇는 **통합 공개 데모 1건** — 조각은 전부 확보, 하나로 엮인 공식 e2e는 미확보. 영향: 작음(조합으로 재현 가능).
- 에이전트 자율배포 채택률/사고율 **정량 시계열** — 미확보. 영향: 작음(정성 권고로 충분).

## tavily 호출 수
- search: 7회 / extract: 4회 / crawl: 0회 / map: 0회
- extract 대상: GitHub Docs(managing-environments) / OneUptime 보호룰 가이드 / alexlavaee 에이전트 CI/CD / Firefly IaC + DeployHQ 자율도(1콜 2URL)
