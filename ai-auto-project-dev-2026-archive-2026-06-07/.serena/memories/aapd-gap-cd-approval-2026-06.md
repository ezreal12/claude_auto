# AAPD gap — CD 배포 자동화 & 사람 승인 게이트 (raw 백업) 2026-06

조사일: 2026-06-07. 시점필터 start_date=2026-01-01. tavily: search 7 / extract 4 / crawl 0 / map 0.

## Q1. 에이전트/CI 주도 배포 자동화 (Cloud Run/Vercel/Fly.io/AWS) + IaC

- kuberns.com/blogs/best-ai-tools-to-deploy-apps-to-cloud "Best AI Tools That Deploy Apps to Cloud (2026)" [2026, B]
  - 배포 자동화 3티어: Tier1 Assisted(GitHub Actions+Cloud Run, full YAML+IAM), Tier2 AI-Automated(Vercel/Netlify/Railway/Render — push하면 deploy, 단 env/start/port 초기설정 수동), Tier3 Agentic(Kuberns — 에이전트가 repo 읽고 stack 추론 후 설정·배포).
- clankercloud.ai/blog/best-paas-for-developers-2026-devops-ide [2026-05-23, B]: Vercel(프론트/Next), Railway(풀스택 MVP), Render(백엔드), Fly.io(글로벌 컨테이너), Cloud Run/App Runner(클라우드네이티브). 코딩에이전트를 인프라에 연결.
- community.fly.io/t/.../25558 [2026, B]: `fly mcp server`로 Claude/Cursor 등 에이전트가 fly.io 조작 가능. `fly launch --from <repo>`는 AI없이도 자동 설정 시도.
- community.fly.io/t/automate-preview-deployments.../3188 [B]: push main=prod, 기타브랜치=preview. superfly/flyctl-actions로 GitHub Actions CD. `args: "deploy -c fly.production.toml"`.
- blaxel.ai/blog/best-ai-agents [2026-03, B]: Claude Code/Codex CLI/Gemini CLI는 자체 인프라/제어가능 클라우드 실행. GitHub Copilot Coding Agent는 GitHub Actions 안에서 실행(native CI/CD).
- codelabs.developers.google.com/sdlc (기존메모리 aapd-end-to-end): Google "AI Agent End to End" build+test+deploy(Cloud Run) [A].
- 판정: **가능**. 멀티플랫폼 패턴·MCP·에이전트 다수 확인.

## Q1 IaC(Terraform) 자동생성·적용

- firefly.ai/blog/2026-predictions-ai-wont-kill-iac [2025-11-12 게시지만 2026 예측, B]: IaC-first 에이전틱 워크플로 7단계 — (1)요청분석 (2)Terraform/Pulumi/Crossplane 코드생성 (3)feature branch 커밋 (4)CI: policy check+cost estimation+compliance (5)**human이 PR 리뷰 또는 approval agent가 규칙검증** (6)merge후 CD가 terraform apply (7)endpoint/cred 리포트.
- circleci.com/blog/automating-infrastructure-as-code-changes-with-an-ai-agent [B]: kagent로 "Create Terraform for t3.micro EC2..." 프롬프트→코드생성→PR.
- dev.to/aws-builders/how-i-built-an-ai-terraform-review-agent [B]: PR마다 Terrascan 스캔→Gemini가 Approve/Approve-with-changes/Reject 판정. ECS+Lambda+ALB+ACM, GitHub Actions.
- wcollins.io/posts/2026/ai-through-iac-not-instead-of-it [2026, B]: Terraform MCP server가 에이전트에 공식 provider docs/schema/policy 제공. "IaC는 더 이상 UI가 아니라 어셈블리어, 에이전트가 자연어→HCL 컴파일".
- firefly.ai/academy/terraform-ai [B]: Firefly Runners — PR시 자동 terraform plan, **merge 후 자동 terraform apply**.
- 판정: **가능(부분)**. 생성·plan·PR은 성숙. apply는 거의 항상 human/approval-agent 게이트 뒤. "에이전트 자율 apply"는 권장되지 않음.

## Q2. 사람 승인 게이트 메커니즘 (핵심)

### GitHub Environments protection rules (1차 — A급, 공식 docs)
- docs.github.com/.../managing-environments-for-deployment [A, 공식]:
  - Required reviewers: 최대 **6명/팀**. **단 1명만 승인하면 진행**(최소 N명 강제 불가는 native 한계).
  - **Prevent self-review** 옵션: 워크플로 트리거한 사람은 승인 불가(보안).
  - Wait timer: 분 단위. **타이머는 모든 필수승인 후 시작**.
  - Branch/Tag 제한, Environment secrets(룰 통과 후에만 접근).
- docs.github.com/.../reviewing-deployments [A]: 승인 대기 job은 "Waiting" 상태. **30일 내 미승인시 워크플로 자동취소**. "Start all waiting jobs"로 룰 bypass 가능.
- **플랜 제약(중요)**: Environments/secrets/protection rules는 public repo는 전 플랜 가능. **private repo의 required reviewers/wait timer는 GitHub Enterprise 필요**(Pro/Team에선 secret/branch만). community discussion #30156(2026-04), #186436(2026-02)에서 소규모팀 불만 확인 [B].

YAML(공식 패턴):
```yaml
jobs:
  deploy-production:
    runs-on: ubuntu-latest
    needs: deploy-staging
    environment:
      name: production       # ← Settings>Environments>production에 required reviewers 설정
      url: https://app.example.com
    steps:
      - uses: actions/checkout@v6
      - run: ./deploy.sh production
```
설정 UI: Settings>Environments>(env)>Required reviewers 체크+최대6명+Prevent self-review / Wait timer 분 입력.

### required reviewers는 job 레벨 (workflow 레벨 아님)
- community #88692 [B]: 각 job마다 승인 요구 → 여러 job이면 중복승인 발생. workflow 레벨 승인은 없음.

### Marketplace action 대안 (private repo/세밀제어)
- github.com/marketplace/actions/manual-workflow-approval (trstringer/manual-approval@v1) [B]: GitHub Issue로 승인. `approvers`, `minimum-approvals`, `exclude-workflow-initiator-as-approver`, `fail-on-denial`. **Environments와 달리 minimum-approvals 강제 가능, private repo에서 무료**.

### workflow_dispatch (수동 트리거 게이트)
- 사람이 직접 시작하는 가장 단순한 게이트. community #186436에서 옵션으로 언급 [B].

### Claude plan-mode ExitPlanMode (코드 생성 전 게이트)
- hidekazu-konishi.com/...claude_code_features_settings_reference_2026 [2026, B]: ExitPlanMode 공식 툴. plan 모드=read-only(Read/Glob/Grep/WebFetch/WebSearch/Task만, Edit/Write/Bash mutate 차단). ExitPlanMode가 plan 제시→user approve/reject.
- lucumr.pocoo.org/2025/12/17/what-is-plan-mode [2025-12, B]: plan모드는 프롬프트 강화일 뿐(툴이 실제 read-only로 바뀌는건 아님). "MUST NOT make edits...supercedes any other instructions".
- builder.io/blog/claude-code-updates [2026-03, B]: Auto mode(승인 93% 자동화), `--bare`(스크립트호출), `--channels`(승인프롬프트를 폰으로 relay), cloud auto-fix(PR follow+CI fix).
- codewithmukesh.com/blog/plan-mode-claude-code [2026-02, B]: `plansDirectory` 설정, plan을 md로 저장.

### PR required review
- 기존 메모리(aapd-howto-glue) 3중게이트와 일치: test+CI+사람리뷰.
- 판정: **가능**. 다층 메커니즘 모두 공식/검증.

## Q3. 승인 게이트 배치 전략 (어디에 최소로)

- deployhq.com/blog/agentic-workflows-explained [2026-04-22, B]: 4단계 자율도 모델 —
  | Level | Agent | Human |
  | Assist | 코멘트 제안 | 리뷰+구현+배포 |
  | Draft | PR 생성 | 리뷰+merge |  ← **"대부분 팀의 올바른 기본값(right default)"**
  | Auto-merge | PR+CI통과시 merge | 모니터링 |
  | Autonomous | 전체 자동 | 가드레일 설정+사후리뷰 | ← 내부툴/비프로덕션만
  - 권고: Draft에서 시작, task type별로 신뢰 쌓이면 Auto-merge로. "human stays in loop where it matters: reviewing code, approving merges, deciding what gets deployed".
- aws.amazon.com/prescriptive-guidance/.../cicd-and-automation (agentic serverless) [A, AWS공식]: 단계 — build→test→**Manual or auto approval(cost impact+checklist 리뷰)**→deploy→post-deploy smoke test→monitor. 승인 게이트는 **배포 직전 1곳** 명시.
- alexlavaee.me/blog/agent-operated-cicd-pipelines [B]: confidence 기반 라우팅 — `>=0.90 auto_approve / 0.70-0.90 human_review(environment: requires-approval) / <0.70 reject`. 사람 게이트를 **중간 신뢰도에만** 두는 최소개입 전략.
- deployflow.co/blog/autonomous-ai-agents-production [B]: 임계값 초과 트랜잭션엔 승인게이트 영구 유지. 4단계 성숙도(manual→triggered with gates→bounded autonomy→self-improving).
- **정석(종합)**: end-to-end에서 사람 게이트 2곳 — (1) **plan/PR 승인**(코드 생성 후 merge 전, ExitPlanMode 또는 PR review) + (2) **프로덕션 배포 직전**(Environments required reviewer). staging은 게이트 없이 자동. 신뢰 쌓이면 저위험 task는 (1)을 confidence 기반 auto-approve로 완화.
- 판정: **가능**. 2026 권고 일관(Draft 기본+배포전 승인).

## Q4. 안전장치 (롤백/카나리/시크릿/비용가드)

- medium.com/@krishnafattepurkar/...complete-2026-guide [2026, B]: 카나리(5%→25%→50%→100%, 10-15분 모니터)가 2026 best balance. health endpoint 기반 자동롤백. GitHub Secrets(암호화 at rest, never logged).
- railway.com/p/best-continuous-deployment-tools-2026 [2026, B]: 진짜 CD 요건 — merge시 자동배포(사람 클릭 없음), rollout(rolling/blue-green/canary), traffic shifting N%, health-check 실패시 자동롤백. Harness=AI canary verification(Datadog/Prometheus 메트릭 비교 자동 promote/rollback).
- gitnexa.com/blogs/cicd-pipeline-setup-guide [2026, B]: blue-green(즉시롤백), canary(Netflix), feature flags(LaunchDarkly/Unleash), SonarQube.
- github.com/orgs/community/discussions/175488 [2026-06-01, B]: GitHub Actions 자동롤백은 native 없음 — custom step/script 필요. RevertProof(OSS action)로 merge 전 "revert 가능한지" 검증.
- mindstudio.ai/blog/managing-deployment-costs-ai-coding-agents [2026, B] (비용가드 핵심): 에이전트가 하루 수십 커밋→매 푸시 빌드/preview/prod deploy 비용 폭발. 대책: Vercel "Cancel previous deployments"(같은브랜치 새커밋시 이전빌드 취소), Vercel API로 큐 체크, Fly.io/Railway 고정compute가 50빌드/일엔 더 저렴, self-hosted runner.
- upsun.com/blog/infrastructure-for-ai-agents [2026, B]: "machine-speed mistakes need machine-speed containment" — 초단위 파괴적 호출은 사후 모니터링으론 못 막음. 아키텍처에 내장: 실제 분리된 환경, 파괴호출 견디는 백업, 협상없이 롤백 가능한 canonical state. governance=Policy-as-Code.
- tech-insider.org/...tutorial-2026 [2026-03-24, B]: GitHub Actions 2026 가격 $0.004/min(Jan 2026 변경), private 무료할당(Free 2000/Pro·Team 3000/Ent 50000 min). image signing.
- 판정: **가능(부분)**. 카나리/롤백/시크릿/비용 패턴 풍부. 단 GitHub Actions 자체 자동롤백은 custom 필요(플랫폼 PaaS/Argo/Harness 의존).

## Q5. 승인게이트 포함 end-to-end 공개 예제

- tech-insider.org/github-actions-ci-cd-pipeline-tutorial-2026 [2026-03-24, B]: lint→test→Docker build(multi-platform+image signing)→staging 배포→**프로덕션 human approval gate**→알림. Node.js Express 실앱, ghcr.io, SSH로 VM 배포. 전체 YAML 단계별.
- devactivity.com/insights/enhancing-cicd-manual-approval... [2026, B]: test→build→deploy(environment: production=승인) 완전 YAML.
- github.com/github/awesome-copilot/blob/main/instructions/github-actions-ci-cd-best-practices.instructions.md [A, GitHub공식 repo]: 53KB 베스트프랙티스 instruction 파일(workflow구조/secret/caching/matrix/deploy strategy/OIDC). Copilot용.
- alexlavaee.me/blog/agent-operated-cicd-pipelines [B]: 에이전트 운영 CI/CD 전체 YAML(analysis matrix→decision→auto-approve/human-review/security-block, reusable agent-module.yml).
- oneuptime.com/blog/.../github-actions-environment-protection-rules [2026-01-25, B]: multi-stage(build→deploy-dev→deploy-prod) YAML + environment 문서화 템플릿.
- stackoverflow.com/questions/64593034 [B]: reusable deploy.yml + environment 동적선택 패턴.
- codelabs.developers.google.com/sdlc [A, 기존메모리]: Google 워크숍 build+test+deploy Cloud Run.
- 판정: **가능**. 승인게이트 포함 전체 YAML 튜토리얼·공식 instruction·에이전트 운영 예제 다수 공개.

## 충분성 소결론
**충분(배포+승인게이트 영역)**. 기존메모리(CI/test/hook)가 못 다룬 CD·승인게이트 공백이 이번 조사로 메워짐. Q1-Q5 전부 "가능", IaC apply·GitHub native 자동롤백만 "부분"(게이트/외부플랫폼 의존). private repo Enterprise 제약은 명시 필요.

## 확보 못한 것
- private repo에서 Enterprise 없이 minimum-approvals 강제하는 native 방법(→ marketplace action 우회만).
- 특정 코딩에이전트(Claude Code)가 ExitPlanMode 승인 후 GitHub Actions 배포까지 자동으로 잇는 단일 공개 e2e 데모(조각은 다 있으나 통합 1건은 미확보).
- 정량(에이전트 자율배포 채택률/사고율) 시계열.

## [2026-06-07 확장조사] PR 리뷰·머지 게이트 자동화 (범위 확장)
- **리뷰 자동화**: `/code-review` 공식 플러그인(멀티에이전트+confidence 필터, A급) 또는 `claude-code-action@v1`(GitHub Actions on:pull_request, A급)으로 PR 리뷰 무인화 가능. confidence 임계값(기본 80) 기반 false-positive 필터.
- **머지 자동화**: `gh pr review --approve + gh pr merge --auto`; branch protection(required status checks + required approvals) 충족 시 GitHub가 자동 머지. **private repo는 GitHub Pro/Team 이상 필요**.
- **라우팅 전략**: confidence ≥ 0.90 AND 저위험(docs/소형) → 자동 approve+merge; 0.70~0.90 → 사람 게이트 유지; < 0.70 → reject. Stripe 사례: docs→소형→전체 4주 점진 확대.
