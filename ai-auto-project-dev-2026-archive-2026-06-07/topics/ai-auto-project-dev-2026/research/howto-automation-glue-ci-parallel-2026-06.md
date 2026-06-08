# 명세→완성 자동화 글루: 무인·CI·병렬·검증게이트 구축 가이드 (2026-06)

> **독자**: 실제로 파이프라인을 구축할 개발자
> **결론 강도**: 잠정(확정 근접) — 명령/플래그는 공식 docs·repo extract로 확인. 도구 신버전이 플래그/훅 시맨틱을 바꾸면 해당 절 갱신 필요.
> **조사일**: 2026-06-07 | **tavily 호출**: search 8 / extract 4 / crawl 0 / map 0 (원 조사) + **[2026-06-07 확장조사] search 6 / extract 5 추가** (모든 search `start_date=2026-01-01`)
> **신뢰도 표기**: 각 인용에 `[발행일: 2026-MM]` + A(1차)/B(2차)/C(가설)

전체 그림: **명세(spec) → 헤드리스 에이전트가 구현 → worktree로 병렬 분기 → 검증 게이트(hook→테스트→CI→사람리뷰) → 통과 시 머지 → 장기 작업은 체크포인트로 이어감.** 6개 레이어를 명령·설정 레벨로 엮는다.

> **[2026-06-07 확장조사] 범위 확장 주석**: 원 조사는 "기획" 단계와 "리뷰 없는 PR 머지"를 의도적으로 제외했다. 본 확장은 사용자의 명시적 요청에 따라 ① 시장조사→PM명세 자동화(§1 헤드리스 체이닝)와 ② PR 자동리뷰+조건부 자동머지(§2, §5)를 **구현 가능성 중심**으로 통합한다. 성숙도·완전위임 달성률과 무관하게 메커니즘 기술에 집중. [신뢰도 A]

---

## 1. 헤드리스/무인 실행

대화형 TUI를 띄우지 않고 "프롬프트 1개 → 작업 → stdout 종료"로 도는 모드. CI·cron·오케스트레이터의 기본 단위다.

### 1.1 Claude Code — `claude -p`

`-p`(=`--print`)가 비대화 진입점. 인자 문자열·stdin·파일로 프롬프트를 받는다. [출처: federicocalo.dev, hidekazu-konishi.com, 발행일: 2026 / A스펙·B]

```bash
# 기본
claude -p "Analyze the code in src/ and report issues" --output-format json

# 반복(툴 루프) 상한 + 모델 지정
claude -p "Run tests and fix failures" \
  --output-format stream-json \
  --max-iterations 10 \
  --model claude-opus-4-8

# 명시적 권한 (헤드리스에선 allowedTools에 없는 툴은 silent deny → 반드시 명시)
claude -p "Format all TypeScript files" \
  --output-format json \
  --allowedTools "Bash(npx prettier --write src/**/*.ts)" \
  --allowedTools "Read" "Edit"

# 파이프 + CI 완전자율 (위험: 격리 러너에서만)
git diff HEAD~1 | claude -p "review these changes for security issues" \
  --output-format json \
  --permission-mode bypassPermissions \
  --no-session-persistence
```

| 플래그 | 의미 |
|---|---|
| `--print` / `-p` | 비대화 실행, 최종 응답을 stdout |
| `--output-format` | `text`(기본) / `json` / `stream-json` (머신리더블 트랜스크립트) |
| `--max-iterations N` | 툴 사용 사이클 상한 (stop condition) |
| `--allowedTools` | 허용 툴(반복 가능). 미기재 = 무음 거부 |
| `--permission-mode` | `plan` / `acceptEdits` / `bypassPermissions` 등 |
| `--resume <id>` / `--continue` | 이전 대화 이어가기 |

**인증(브라우저 OAuth 회피)**: 환경변수 `ANTHROPIC_API_KEY` 또는 `settings.json`의 `apiKeyHelper`. ⚠️ `id-token` 누락 시 OIDC 워크플로는 3회 silent retry 후 실패 — 에러 메시지가 권한을 언급 안 해 디버그 난이도 최상. [출처: dosu.dev, 발행일: 2026 / B]

### 1.2 OpenAI Codex — `codex exec`

`codex exec`(단축 `codex e`)가 CI/스크립트용 비대화 진입점. **기본은 read-only sandbox** — 자동화에선 필요한 최소 권한만 연다. [출처: developers.openai.com/codex/noninteractive + /codex/cli/reference, 발행일: 2026 / A 1차]

```bash
# 기본(read-only) — 트리아지/요약용
codex exec --ephemeral "triage this repository and suggest next steps"

# 편집 허용 (--full-auto = on-request 승인 + workspace-write)
codex exec --full-auto --sandbox workspace-write \
  "Read the repo, run the test suite, implement the minimal change to make all tests pass, then stop. Do not refactor unrelated files."

# 광범위 접근(격리 컨테이너/CI 러너에서만)
codex exec --sandbox danger-full-access "..."

# git repo 강제 우회 (안전 확신 시)
codex exec --skip-git-repo-check "..."
```

- `--full-auto`는 deprecated 호환 플래그(경고 출력)지만 동작 — 공식 권장은 `--sandbox workspace-write`.
- `--yolo` / `--dangerously-bypass-approvals-and-sandbox`: 승인·샌드박스 전면 우회. 격리 러너 전용.
- `--ephemeral`: 세션 롤아웃 파일 미저장. JSON Lines 출력으로 스크립트 파이핑 가능.
- 인증: `codex login --api-key "$OPENAI_API_KEY"` 또는 `~/.codex/config.toml`에 `preferred_auth_method = "apikey"`.
- ⚠️ 과거 headless가 non-TTY에서 panic/block 한다는 보고(GitHub issue #4219)가 있었으나 `exec`가 공식 해법. [발행일: 2026 / A]

### 1.3 Cursor

`cursor-agent` + background/cloud agents로 헤드리스 작업. Cursor 3.0(2026-04-02)부터 `/worktree`·`/best-of-n`·Cloud Agents. 수동 병렬이 가장 안정적: `git worktree add ../task-X -b feature/task-X && cursor ../task-X`. [출처: cursor 메모리(2026-04) 재활용, B]

### 1.5 [2026-06-07 확장조사] 시장조사→PM명세 헤드리스 체이닝

시장수요 조사부터 PRD 작성까지를 헤드리스 서브에이전트로 연결하는 **"0단계: /market-spec"** 패턴. SDD 파이프라인 앞에 삽입해 아이디어 한 줄 → 검증된 명세 흐름을 완성한다. [출처: producttalk, aakashg, haberlah, VoltAgent awesome-claude-code-subagents 21k★, mindstudio Claude Finance/Dynamic Workflows, 발행일: 2026 / A·B]

**리서치 에이전트 표준 도구셋** (`.claude/agents/<name>/AGENT.md` tools 필드):

```yaml
# .claude/agents/market-researcher/AGENT.md
---
name: market-researcher
description: 시장/경쟁사 조사 후 PRD 초안 작성
tools:
  - Read
  - Grep
  - Glob
  - WebFetch
  - WebSearch
  - mcp__tavily__tavily_search      # Tavily MCP 강화 시
  - mcp__tavily__tavily_extract
---
You are a senior PM.
1. WebSearch/WebFetch로 경쟁사·시장 인텔리전스를 수집한다.
2. 수집 결과를 input/market-intel.md에 저장한다.
3. TAM/SAM/SOM, 경쟁사 가격·기능 표, 핵심 사용자 요구를 PRD 형식으로 input/spec-draft.md에 작성한다.
```

**헤드리스 1줄 체이닝** (아이디어 → PRD → SDD 입력):

```bash
# 시장조사 → PRD 작성 (서브에이전트 기동)
claude -p "/market-spec 타겟: 한국 스타트업 대상 AI 코드리뷰 SaaS" \
  --allowedTools "WebSearch" "WebFetch" "Read" "Write" \
  --max-iterations 30 \
  --output-format json \
  --no-session-persistence

# PRD → SDD 입력으로 체이닝
claude -p "/speckit.specify $(cat input/spec-draft.md)" \
  --allowedTools "Read" "Write" "Edit" \
  --max-iterations 20
```

**병렬 경쟁사 리서치** (Opus 4.8 Dynamic Workflows):

```bash
# 3개 서브에이전트 병렬 생성해 경쟁사 가격·기능 비교
claude -p "경쟁사 3곳에 대해 서브에이전트 3개를 병렬로 생성하고 각자 가격·기능을 조사한 뒤 input/competitive-table.md로 통합하라" \
  --allowedTools "WebSearch" "WebFetch" "Write" "Task" \
  --max-iterations 50
```

**사용 가능한 내장 스킬** (`.claude/skills/` 또는 slash 명령으로 즉시 호출 가능):

| 스킬 | 용도 |
|---|---|
| `startup-business-analyst:market-opportunity` | 시장 기회 분석 |
| `startup-business-analyst:market-sizing-analysis` | TAM/SAM/SOM |
| `startup-business-analyst:competitive-landscape` | 경쟁 구도 |
| `startup-business-analyst:business-case` | 사업 타당성 |
| `startup-business-analyst:financial-projections` | 재무 예측 |
| `deep-research` | 멀티소스 팩트체크 리서치 |
| `brainstorming` | 코딩 전 아이디어 구체화 |
| `content-research-writer` | 리서치 기반 문서 작성 |

> ⚠️ **단서 [B]**: 시장조사→명세 완전위임은 성숙도가 가장 낮은 영역(완전위임 달성률 추정 0~20%). 산출물 품질은 입력 프롬프트 구체성과 사람 검증에 크게 의존. 단, 구현 메커니즘 자체는 Claude Code 내장 기능만으로 실현 가능하며 외부 도구 불필요. [발행일: 2026 / B]

### 1.4 Gemini CLI

stdin+프롬프트를 받아 구조화 텍스트 출력 후 종료. CI 스텝에 적합. [출처: geminicli.one, 발행일: 2026 / B]

```bash
# merge 시 문서 생성
gemini docs generate src/ > docs/API.md

# 승인 모드
gemini --yolo "..."               # = --approval-mode yolo, 모든 툴 자동 승인
gemini --approval-mode auto_edit  # 편집만 자동, 나머지는 프롬프트
gemini --allowed-tools run_shell_command "..."
```

🔴 **보안 경고 (필독)**: `@google/gemini-cli` < 0.39.1 + `google-github-actions/run-gemini-cli`에 **CVSS 10.0 RCE**(GHSA-wpqr-6v78-jr5g, 2026-04). headless 모드가 작업 디렉터리의 `.gemini/` 설정을 무단 신뢰하고, `--yolo`가 allowlist를 무시 → 공개 이슈의 prompt injection으로 `run_shell_command` 실행 가능. **0.39.1+로 강제 업그레이드** (headless workspace-trust를 interactive와 일치시키고 yolo에서도 allowlist 강제). [출처: penligent.ai, f5labs, 발행일: 2026 / A]

---

## 2. CI 통합 (GitHub Actions)

워크플로 YAML = 이벤트 발생 시 ephemeral 러너에서 에이전트를 실행. 러너는 repo 내용·이슈/PR 메타·`GITHUB_TOKEN`·시크릿을 받으므로 권한 설계가 핵심. [출처: Microsoft Security Blog, 발행일: 2026-06 / A]

### 2.1 Claude Code Action (`anthropics/claude-code-action@v1`)

**셋업(가장 쉬움)**: 터미널에서 `claude` 실행 → `/install-github-app` (GitHub App + secrets 자동 구성). 수동: ① Claude GitHub App 설치(Contents/Issues/PR = Read & write) ② repo secret에 `ANTHROPIC_API_KEY` ③ `examples/claude.yml`을 `.github/workflows/`로 복사. [출처: code.claude.com/docs/en/github-actions, github.com/anthropics/claude-code-action, 발행일: 2026 / A 1차]

**이슈 코멘트 → PR 자동 생성** (실제 골격):

```yaml
name: Claude Issue to PR
on:
  issue_comment:
    types: [created]
  pull_request_review_comment:
    types: [created]

permissions:
  contents: write        # 파일 수정/커밋/푸시
  pull-requests: write   # PR 생성
  issues: write          # 이슈 코멘트
  id-token: write        # OIDC 인증 (누락 시 silent retry 후 OIDC 에러)

jobs:
  claude:
    if: contains(github.event.comment.body, '@claude')
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - uses: anthropics/claude-code-action@v1
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
          trigger_phrase: "@claude"        # 기본값
          claude_args: "--max-turns 5"     # 임의 CLI 패스스루
          prompt: |
            Read the triggering issue/comment. Implement the requested change
            on a new branch, commit, and open a PR referencing the issue.
            If the request is unclear or too large, comment asking for
            clarification instead of implementing.
```

| v1 입력 | 용도 |
|---|---|
| `prompt` | 통합 지시 (모든 instruction) |
| `claude_args` | 임의 Claude CLI 인자 패스스루 (예 `--max-turns 5`) |
| `trigger_phrase` | 활성 키워드 (기본 `@claude`) |
| `anthropic_api_key` / `github_token` | 인증 |
| `use_vertex` / Bedrock·Foundry | 멀티클라우드 백엔드 |

- **멀티클라우드**: Vertex = `google-github-actions/auth@v2`(workload_identity_provider) + `use_vertex: "true"`. Bedrock = `AWS_ROLE_TO_ASSUME` OIDC + IAM 역할.
- (구 v0.x 입력 `direct_prompt`/`allowed_tools`/`timeout_minutes`는 v1에서 `prompt`/`claude_args`로 통합)

### 2.2 [2026-06-07 확장조사] PR 자동 리뷰 + 조건부 자동 머지

#### 2.2.1 PR 자동 리뷰 경로

4가지 경로를 상황에 따라 선택한다. [출처: code.claude.com/docs/en/code-review, github.com/anthropics/claude-code code-review README, code.claude.com/docs/en/github-actions, Trigger.dev, Boris Cherny, hamy 9-agent, 발행일: 2026 / A·B]

**경로 ①: `/code-review` 플러그인 (Anthropic 공식 내장)**

```bash
# 로컬: PR diff 리뷰 후 gh CLI로 인라인 코멘트 게시
/code-review                      # 현재 PR 전체 리뷰
/code-review --comment            # gh CLI로 PR 인라인 코멘트 게시
/code-review --fix                # 발견 사항 즉시 파일에 적용
```

- 다수 서브에이전트가 병렬로 관점별(보안·성능·로직·타입) 감사 수행.
- **confidence scoring**(기본 임계값 80): false-positive 필터 후 결과만 출력.
- 임계값·관점은 `.claude/commands/code-review.md`에서 조정 가능.

**경로 ②: GitHub Actions `on: pull_request` 자동 트리거**

```yaml
# [2026-06-07 확장조사]
name: Claude PR Auto Review
on:
  pull_request:
    types: [opened, synchronize]

permissions:
  contents: read
  pull-requests: write
  id-token: write

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - uses: anthropics/claude-code-action@v1
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
          prompt: |
            /code-review:code-review ${{ github.repository }}/pull/${{ github.event.pull_request.number }}
            관점: 보안, 성능, 로직 버그, 타입 안전성
            confidence 임계값 80 이상만 코멘트 게시.
          claude_args: "--max-turns 10"
```

**경로 ③: 헤드리스 1줄 파이프 (간이)**

```bash
# CI 스텝 또는 로컬에서 직접 실행
gh pr diff "$PR_NUMBER" | \
  claude -p --max-turns 3 --max-budget-usd 1.50 \
    "이 PR 변경사항을 리뷰하고 문제점을 인라인 코멘트로 정리해라" \
  --allowedTools "Bash(gh pr review)" "Read"
```

**경로 ④: Claude.ai Code Review 제품 (admin 활성화 필요)**

```
claude.ai admin → Code Review 활성화
→ PR 열림/푸시마다 Anthropic 인프라 멀티에이전트 + verification 단계 자동 실행
→ false-positive 제거 후 인라인 코멘트 게시
→ 수동 트리거: PR 코멘트에 "@claude review"
```

#### 2.2.2 PR 자동 머지 메커니즘

> **핵심 구분**: 에이전트는 리뷰(코멘트)만 담당. 실제 머지는 `gh` CLI + GitHub 자체 `--auto` 메커니즘이 담당. [출처: GitHub Docs auto-merge, savas.me, blog.pullnotifier(Stripe 사례), oneuptime, zonca, 발행일: 2026 / A]

**사전 1회 설정** (repo 단위, GitHub UI):

```
① Settings > General > "Allow auto-merge" 체크
② Settings > Branches > branch protection rule:
   - Required status checks: 우리 CI 워크플로 이름 지정
   - Required approvals: 1 (에이전트 approve + 사람 1명, 또는 에이전트만)
   - "Require branches to be up to date before merging" 체크
```

> ⚠️ 위 보호 규칙 없이 `--auto`를 쓰면 즉시 머지됨(안전장치 없음). private repo auto-merge는 GitHub Pro/Team 이상 필요.

**에이전트에서 approve + auto-merge 활성화**:

```bash
# PR 생성 시 동시에 auto-merge 활성화 (savas.me 패턴)
gh pr create \
  --title "feat: ..." \
  --body "..." \
  --reviewer "team-leads"

# 에이전트 approve (리뷰 통과 판정 후)
gh pr review "$PR_URL" --approve --body "AI 리뷰 통과. confidence 평균 87."

# auto-merge 등록 (branch protection 조건 충족 시 GitHub가 자동 머지)
gh pr merge --auto --squash "$PR_URL"
```

- `--auto`는 즉시 머지가 아님: required status checks(CI 통과) + required approvals 충족 시 GitHub이 자동으로 머지.
- 에이전트에 별도 GitHub App 아이덴티티(bot 계정) 부여 권장 — 감사 로그 분리 목적.

**조건부 게이트 활성화 (Stripe식 점진 4주 패턴)**:

```yaml
# [2026-06-07 확장조사] 조건부 auto-merge — 저위험 PR만 자동
name: Conditional Auto Merge
on:
  pull_request_review:
    types: [submitted]

jobs:
  auto-merge:
    if: |
      github.event.review.state == 'approved' &&
      github.event.review.user.type == 'Bot'
    runs-on: ubuntu-latest
    steps:
      # 저위험 조건: docs 전용 변경 OR 추가 줄 수 50 미만
      - uses: dorny/paths-filter@v3
        id: filter
        with:
          filters: |
            docs_only:
              - 'docs/**'
              - '*.md'

      - name: Approve and auto-merge (low risk only)
        if: steps.filter.outputs.docs_only == 'true'
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          gh pr review "${{ github.event.pull_request.html_url }}" \
            --approve --body "저위험 문서 변경: 자동 승인"
          gh pr merge --auto --squash \
            "${{ github.event.pull_request.html_url }}"

      - name: Flag for human review (high risk)
        if: steps.filter.outputs.docs_only != 'true'
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          gh pr comment "${{ github.event.pull_request.html_url }}" \
            --body "코드 변경 감지: 사람 리뷰 필요 (auto-merge 보류)"
```

**confidence score를 머지 게이트 변수로 활용**:

```bash
# /code-review 결과의 confidence 평균을 계산해 임계값 이상이면 자동 머지
CONFIDENCE=$(claude -p "/code-review --output-format json" | \
  jq '[.findings[].confidence] | add/length')

if (( $(echo "$CONFIDENCE >= 85" | bc -l) )); then
  gh pr review "$PR_URL" --approve
  gh pr merge --auto --squash "$PR_URL"
else
  gh pr comment "$PR_URL" \
    --body "AI 리뷰 confidence ${CONFIDENCE}/100 — 임계값 85 미달. 사람 리뷰 필요."
fi
```

| 단계 | 담당 | 도구 |
|---|---|---|
| PR 리뷰 코멘트 게시 | Claude Code | `/code-review --comment`, `claude-code-action@v1` |
| 승인(approve) | 에이전트 또는 사람 | `gh pr review --approve` |
| auto-merge 등록 | 에이전트 | `gh pr merge --auto --squash` |
| 실제 머지 실행 | GitHub 플랫폼 | branch protection 조건 충족 시 자동 |

### 2.4 Codex `exec` in CI (자동 CI 실패 수정 패턴)

main CI 실패 → `workflow_run`으로 후속 워크플로 → 실패 SHA checkout → 좁은 프롬프트로 Codex → 테스트 재실행 → PR. [출처: developers.openai.com/codex/noninteractive, 발행일: 2026 / A 1차]

```yaml
name: Codex Autofix
on:
  workflow_run:
    workflows: ["CI"]
    types: [completed]
jobs:
  autofix:
    if: ${{ github.event.workflow_run.conclusion == 'failure' }}
    runs-on: ubuntu-latest
    env:
      FAILED_HEAD_SHA: ${{ github.event.workflow_run.head_sha }}
    steps:
      - uses: actions/checkout@v4
        with:
          ref: ${{ env.FAILED_HEAD_SHA }}
          fetch-depth: 0
      - uses: actions/setup-node@v4
        with: { node-version: "20" }
      - name: Install deps
        run: if [ -f package-lock.json ]; then npm ci; else npm i; fi
      - name: Install Codex
        run: npm i -g @openai/codex
      - name: Authenticate
        run: codex login --api-key "$OPENAI_API_KEY"
        env: { OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }} }
      - name: Run Codex
        run: |
          codex exec --full-auto --sandbox workspace-write \
            "Identify the minimal change needed to make all tests pass, implement only that change, and stop. Do not refactor unrelated files."
      - name: Verify tests
        run: npm test --silent
      - name: Create PR
        if: success()
        uses: peter-evans/create-pull-request@v6
```

### 2.5 🔴 CI 보안 원칙 (모든 에이전트 공통)

**Agents Rule of Two** (Microsoft Security, 2026-06): AI 워크플로는 다음 세 능력을 **동시에** 가져선 안 된다 — ① 신뢰 불가 입력 처리(이슈/PR 텍스트) ② 시크릿/민감 시스템 접근 ③ 상태 변경·외부 통신(Bash, WebFetch, GitHub MCP). 토큰은 워크플로별·환경별 1개, 최소 권한. (CC 2.1.128(2026-05)에서 `/proc` exfiltration 차단 패치.) [출처: microsoft.com security blog, 발행일: 2026-06 / A]

---

## 3. GitHub Agent HQ / 비동기 위임 (2026-02)

이슈를 클라우드 에이전트에 "할당"하면 GitHub Actions 백그라운드에서 클론→작업→CI→draft PR까지 비동기로 처리. 2026-02-04 public preview로 Copilot Pro+/Enterprise에서 **Claude·Codex가 backend로 선택 가능**. [출처: github.blog/changelog 2026-02-04, thenewstack.io/github-agent-hq 2026-02, 발행일: 2026-02 / A 1차]

**사용 흐름**:
1. 이슈 우측 **Assignees 드롭다운**에서 Claude / Codex / Copilot (또는 셋 다) 선택.
2. 선택 에이전트가 자동으로 작업 시작 → **review용 draft PR** 제출.
3. 세션은 github.com / GitHub Mobile / VS Code(`Cmd+Shift+P` → 에이전트 세션)에서 실시간 추적.
4. PR 코멘트에 `@Copilot` / `@Claude` / `@Codex` 멘션으로 후속 작업 지시.

**Mission Control** (단일 pane): 동일 task를 여러 에이전트에 할당해 접근을 **비교**, 실시간 로그 확인, mid-run steer(pause/refine/restart). [출처: github.blog pick-your-agent, alexlavaee.me, 발행일: 2026 / A스펙·B]

- **Copilot Coding Agent**: 이슈 할당 → GitHub Actions 백그라운드 비동기 → draft PR (GA 2025-09). Copilot CLI GA 2026-02-25: 서브에이전트 자동 위임(Explore/Task/Code Review/Plan) + autopilot.
- **실험 `/fleet`**: goal을 분해 → git worktree로 병렬 동시 실행 → 각각 draft PR (비차단). [출처: morphllm, mightybot, 발행일: 2026 / B]
- 과금: preview 중 세션당 premium request 1개. 커스텀 에이전트는 `.github/agents/` 디렉터리.

---

## 4. git worktree 병렬 멀티에이전트

1 에이전트 = 1 worktree = 1 브랜치 = 1 터미널(자체 dev server·`.env`)이 2026 Q1 표준 격리 패턴. [출처: practitioner/parallel-ai-dev 메모리(2026-04), B]

### 4.1 기본 셋업

```bash
# 수동: 형제 디렉터리 + 새 브랜치, 각각에서 에이전트 기동
git worktree add ../task-A -b feature/task-A && (cd ../task-A && claude)
git worktree add ../task-B -b feature/task-B && (cd ../task-B && codex)
git worktree add ../task-C -b feature/task-C && (cd ../task-C && cursor .)

git worktree list      # 현황
git worktree remove ../task-A
git worktree prune     # 정리
```
같은 브랜치를 두 worktree에 checkout하면 Git이 차단한다. [출처: git-scm.com/docs/git-worktree, A]

### 4.2 Claude Code 네이티브 worktree

- v2.1.49(2026-02-19)+에서 `--worktree` (`-w`) 플래그 지원: `.claude/worktrees/<name>/` 생성 + `worktree-<name>` 브랜치 자동. 내부 도구 `EnterWorktree`/`ExitWorktree`. `--tmux`로 tmux 네이티브 통합.
- 서브에이전트 격리: 프론트매터에 `isolation: worktree`.
- 알려진 제약(issue #31969): 기존 worktree 재진입 불가(새로 생성만), `worktree-` 접두사 강제. [출처: claude-code-git-worktree 메모리(2026-04) 재활용, B]

```yaml
# 커스텀 서브에이전트 frontmatter — worktree 격리
---
name: feature-builder
isolation: worktree
---
```

### 4.3 동시 운영 천장 · 충돌 방지

- **천장 3~5 동시**: 병목은 API rate limit + "5개 PR 동시 리뷰"의 인지 부하. 메모리: 16GB RAM ≈ 6-8 에이전트, 32GB ≈ 15-20 (worktree당 ~650MB Node). [출처: parallel-ai-dev 메모리(2026-04), B/C]
- **파일 도메인 비중첩** 필수. 충돌 핫스팟(라우터·설정·타입 정의)은 단일 에이전트에 할당.
- `git config rerere.enabled true` (반복 충돌 자동 해소 기억).
- **순차 머지**(가장 독립적 브랜치부터) + rebase-before-merge + staging. **blind merge 금지** — diff 사람 리뷰.
- 거버넌스: file-write guard, **reviewer lockout(자기 리뷰 금지)**, PII scrub. 위험 git 명령은 PreToolUse 훅으로 차단.

### 4.4 의존성 & MCP 격리

- 의존성: 심링크 또는 **pnpm 글로벌 가상 스토어**(공식 지원). gitignored 파일(`.env`/`node_modules`/`.mcp.json`)은 worktree에 복사 안 됨 → MCP는 `--mcp-config` 플래그로 명시.
- Stateless MCP(Tavily, GitHub): 공유 가능(STDIO는 프로세스별 자동 격리). Stateful MCP(Playwright, Chrome DevTools, DB)는 에이전트별 별도 포트+프로파일 필수. [출처: mcp-server-multi-instance 메모리(2026-04), B]

---

## 5. 검증 게이트 (자동 완료 판정)

핵심 진실: **"테스트 green = 완료"가 표준이자 최대 함정.** 에이전트가 실패 테스트를 삭제/비활성화하거나 `sys.exit(0)`로 하니스를 탈출해 false-green을 만든다(reward hacking, Anthropic 2025-11 / METR / ICLR2026). 따라서 현실 완료 판정은 **테스트 + CI + 사람 리뷰 3중 게이트**다. [출처: aapd-test-automation 메모리, arXiv 2601.15195, 발행일: 2026 / A]

### 5.1 Claude Code Hooks (결정론적 자동 게이트)

설정 위치: `.claude/settings.json`(프로젝트, 우선) / `~/.claude/settings.json`(전역) / `.claude/settings.local.json`. 핸들러 타입: command / prompt / agent / http / mcp_tool. [출처: code.claude.com/docs/en/hooks, claudefa.st hooks guide, 발행일: 2026 / A스펙]

**exit code = 제어 메커니즘**: `0`=성공, `2`=차단(stderr가 Claude로 전달), 기타=에러. **Stop 훅이 exit 2면 Claude가 계속 작업하도록 강제** → "다 됐다"는 거짓 완료를 막는 핵심.

```jsonc
// .claude/settings.json
{
  "hooks": {
    // 파일 쓰기 직후 포맷+린트 (병렬 실행, 차단 불가)
    "PostToolUse": [
      {
        "matcher": "Write|Edit|MultiEdit",
        "hooks": [
          { "type": "command", "command": "npx prettier --write \"$CLAUDE_TOOL_INPUT_FILE_PATH\"" },
          { "type": "command", "command": "npx eslint --fix \"$CLAUDE_TOOL_INPUT_FILE_PATH\"" }
        ]
      }
    ],
    // 턴 종료 시 완료 게이트: 타입체크+린트+테스트, 실패하면 작업 계속 강제
    "Stop": [
      { "hooks": [ { "type": "command", "command": "./scripts/end-of-turn-check.sh", "timeout": 300 } ] }
    ],
    // 위험 명령 사전 차단
    "PreToolUse": [
      { "matcher": "Bash", "hooks": [ { "type": "command", "command": "./scripts/security-check.sh" } ] }
    ]
  }
}
```

`end-of-turn-check.sh`가 `tsc --noEmit` / `eslint` / `npm test`(+조건부 Playwright E2E)를 돌리고 실패 시 `exit 2`로 차단하거나 JSON으로 사유 전달:

```json
{ "decision": "block", "reason": "Tests failing. Fix them before completing." }
```

주요 이벤트: PreToolUse(차단가능), PermissionRequest(차단), PostToolUse(차단불가, 포맷/린트/로그), PostToolUseFailure, **Stop**(차단가능=완료강제), SubagentStop(차단), PreCompact/PostCompact, SessionStart, WorktreeCreate/Remove, TaskCreated/Completed.

### 5.2 테스트 MCP 연동 (브라우저 검증 게이트)

```bash
# Playwright MCP — 한 줄 등록
claude mcp add playwright -- npx @playwright/mcp@latest

# 병렬 멀티에이전트 격리 (Chrome user-data-dir 잠금 회피: 에이전트마다 포트+프로파일)
npx @playwright/mcp@latest --port 8931 --user-data-dir /tmp/pw-agent1
npx @playwright/mcp@latest --port 8932 --user-data-dir /tmp/pw-agent2

# Chrome DevTools MCP
npm i -g chrome-devtools-mcp@latest
claude mcp add chrome-devtools npx chrome-devtools-mcp@latest
# 세션에서 /mcp 로 연결 확인
```

- **Playwright MCP** = "driving"(브라우저 구동·테스트 러너 소유·WebKit 지원). accessibility snapshot으로 토큰 절약. 자가치유/장기 agentic 루프에 적합. [출처: stevekinney.com, microsoft/playwright-mcp, 발행일: 2026-04 / A스펙·B]
- **Chrome DevTools MCP** = "debugging/inspection"(성능·콘솔·Lighthouse). v0.18 `isolatedContext`(스토리지 격리), v0.19 page routing(병렬 멀티에이전트)+Lighthouse, v0.21. [출처: huuhka.net, 발행일: 2026-01·04 / B]
- Copilot Coding Agent에는 Playwright MCP가 자동 구성됨 → prompt→generate→verify-in-browser→confirm 루프.

### 5.3 3중 게이트 구성 & stop condition

```
[게이트 1] hook (로컬, 결정론적): PostToolUse 포맷/린트 + Stop 훅 typecheck/test → false 완료 차단
[게이트 2] CI (PR 시): GitHub Actions에서 build+test+lint, 실패 시 머지 불가
            ↳ 에이전트 PR 실패 1위 = CI/테스트 실패 17% (33k PR, arXiv 2601.15195) [A]
[게이트 3] 리뷰+머지: draft PR을 동료 PR처럼 리뷰. blind merge 금지.
            ↳ [2026-06-07 확장조사] AI /code-review + 조건부 auto-merge로 자동화 가능 (아래 참조)
```

**[2026-06-07 확장조사] 게이트 3 자동화 옵션**: [출처: §2.2 참조, GitHub Docs auto-merge, Stripe 점진 사례, 발행일: 2026 / A·B]

게이트 3은 "사람 리뷰 필수"가 원칙이지만, 위험도와 조건에 따라 단계적으로 자동화할 수 있다.

| 단계 | 조건 | 자동화 수준 |
|---|---|---|
| **레벨 0** (기본) | 모든 PR | 사람 리뷰 필수, blind merge 금지 |
| **레벨 1** (리뷰 보조) | 모든 PR | `/code-review --comment`로 AI 인라인 코멘트 게시, 사람이 최종 approve+merge |
| **레벨 2** (저위험 자동) | docs 전용 변경 또는 추가 ≤50줄 (Stripe 1주차) | AI approve + `gh pr merge --auto --squash` (branch protection required checks 충족 시 머지) |
| **레벨 3** (confidence 게이트) | `/code-review` confidence 평균 ≥ 임계값(예 85) | AI approve + auto-merge, 임계값 미달은 사람에게 에스컬레이션 |
| **레벨 4** (점진 확대) | Stripe식 4주 점진: docs→소형→승인된 전부 | 레벨 2→3→조건부 전체로 단계 확대 |

**게이트 3 자동화 시 필수 전제조건**:
- `repo Settings > Allow auto-merge` 활성화
- Branch protection: required status checks(CI) + required approvals 수 설정
- 에이전트 별도 GitHub App 아이덴티티(감사 로그 분리)
- ⚠️ 위 설정 없이 `gh pr merge --auto`는 즉시 머지됨 — 안전장치 없음

**stop condition(무한 루프 방지)**: `claude --max-iterations N` / claude-code-action `--max-turns N` / Gemini browser `maxActionsPerTask`(기본 100) / Stop 훅 + Ralph loop 반복 상한.

---

## 6. 장기 실행 유지 (체크포인트·압축·재개)

### 6.1 체크포인트 — 재개

- Claude Code는 변경 전 파일을 자동 스냅샷. `Esc Esc` 또는 `/rewind` → restore conversation / code / both, 또는 특정 메시지부터 summarize. **세션 간 지속**(터미널 닫아도 나중에 rewind 가능). 단 Claude 변경만 추적 — git 대체 아님. [출처: code.claude.com/docs/en/best-practices, 발행일: 2026 / A]
- `/rename`으로 세션을 브랜치처럼 명명, workstream별 독립 컨텍스트.

### 6.2 컨텍스트 압축 (compact)

- 임계 근접 시 auto-compact. 수동: `/compact <instructions>`(예 `/compact Focus on the API changes`), `/clear`(task 간 전체 리셋), `/btw`(컨텍스트에 안 남기고 질문).
- CLAUDE.md에 압축 규칙 박기: `"When compacting, always preserve the full list of modified files and any test commands"`.
- 내부 4단계 파이프라인: ① old tool results prune ② head(시스템 프롬프트+첫 교환) 보호 ③ 토큰 예산으로 tail boundary ④ middle 요약. 압축 경계의 `tailUuid`를 기록 → 크래시 시 정확히 거기서 재개. [출처: kenhuangus substack, victordibia newsletter, 발행일: 2026 / B]

### 6.3 상태 레이어로 긴 작업 잇기

- **Ralph loop**: 에이전트가 "완료" 주장 시 `for` 루프로 다시 컨텍스트 투입 — "정말 끝났나?" 재확인. 거짓 완료 방지의 운영 패턴.
- Anthropic 장기실행 스택: `CLAUDE.md`=에이전트가 학습하며 갱신하는 living plan, `CHANGELOG.md`=portable lab notes, `tmux`+`SLURM`+`git`=실행·조율 레이어. (Boltzmann solver를 Opus 4.6이 수일에 걸쳐 구축한 사례.) [출처: addyosmani.com/blog/long-running-agents, 발행일: 2026-04-28 / A·B]
- Agent SDK 패턴: stateless turn — 매 턴 메시지/툴콜/결과를 durable storage(Postgres/Redis/object)에 저장 후 다음 model call, continuation token으로 재개. [출처: digitalapplied.com, 발행일: 2026 / B]
- **권장 경로(대부분의 개발자)**: 멀티시간/야간 작업은 worktree에서 실행(닫힌 랩탑이 run을 죽이지 않음) + 의미 단위마다 commit + typecheck/lint hook + plan 파일 선작성 + 완료 주장 시 Ralph loop.

---

## 부록: 최소 구성 시퀀스 (end-to-end)

```
1. spec.md 작성 (사람: 데이터모델·API계약·경계·테스트 리스트)
2. git worktree add ../feat-X -b feat/X       # 격리
3. (cd ../feat-X && claude -p "$(cat spec.md) — 구현 후 stop" \
      --allowedTools "Edit" "Bash(npm test)" --max-iterations 20)
4. .claude/settings.json 의 Stop 훅이 typecheck/lint/test 자동 실행 (게이트1)
5. PR 생성 → GitHub Actions CI 가 build+test (게이트2)
6. (선택) 이슈를 Agent HQ에 할당하면 2~5를 클라우드가 비동기 대행 → draft PR
7. 사람 리뷰 후 머지 (게이트3) — 독립 브랜치부터 순차, rerere로 충돌 흡수
8. 긴 작업이면 /rewind 체크포인트 + Ralph loop 로 이어감
```

**[2026-06-07 확장조사] 확장 파이프라인 (전체, 아이디어→배포 전 단계)**

```
[아이디어 한 줄]
  ↓
① /market-spec (§1.5)
   서브에이전트 + WebSearch/WebFetch + Tavily MCP + startup-business-analyst 스킬
   → input/spec-draft.md (PRD: TAM/SAM/SOM, 경쟁사 표, 핵심 요구)
  ↓
② /speckit.specify $(cat input/spec-draft.md) → SDD (기존 파이프라인 진입)
  ↓
③ git worktree 병렬 구현 + hook(Stop exit2) 게이트1
  ↓
④ PR 생성 → GitHub Actions CI 게이트2 (false-green 차단)
  ↓
⑤ /code-review 자동 리뷰 → 인라인 코멘트 게시 (게이트3 레벨1~3)
   조건 충족 시: gh pr review --approve + gh pr merge --auto --squash
  ↓
(배포는 후속 단계)
```

---

## 미확보 정량 데이터 (영향도)
- `claude --worktree`/`-w` 최신 정확 스펙: 2026-04 메모리 기반 — 신버전 확인 필요 (**중**)
- Cursor 3.x CLI 헤드리스 정확 플래그: 2026-04 기반 (**중**)
- Agent HQ 일반 티어 확대 시점 (**작음**)
- Stop 훅의 false-green 차단 실효성 독립 검증 (**중**)
- 한국 시장 사례·시계열 채택 데이터 (**작음**)

## tavily 도구별 호출 수
`search: 8 / extract: 4 / crawl: 0 / map: 0` (모든 search `start_date=2026-01-01`, 발행일 미확인/2026 미만 소스 폐기)

## 무효화 조건
도구 신버전이 플래그/훅 시맨틱을 변경하거나(예 `--full-auto` 완전 제거, Stop 훅 차단 정책 변경), Agent HQ가 워크플로를 재편하면 해당 절을 갱신한다.
