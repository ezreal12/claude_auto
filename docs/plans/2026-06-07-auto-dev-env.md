# 자동 개발환경(auto-dev-env) 구현 계획

> **For Claude:** 실행은 **병렬 서브에이전트(Workflow)** 로 한다. T1~T19는 서로 다른 파일이라 **한 웨이브에 동시 작성** 가능하고, 그 뒤 V(검증)만 순차로 한다. 관련 실행 스킬: `subagent-driven-development`.

**Goal:** "아이디어 한 줄 → 시장조사·PM명세 → SDD 구현 → 자동검증/CI → PR 자동리뷰·조건부 자동머지"를 거의 자동으로 흐르게 하는 **재사용 가능한 개발환경 스캐폴드**를 실제 동작 파일로 구축한다. (배포 CD는 사용자 결정에 따라 보류)

**Architecture:** Claude Code 내부 기능(권한모드·hooks·서브에이전트·커스텀 슬래시명령·MCP·헤드리스)으로 4개 레이어(프론트=시장조사, SDD, 검증게이트, 백=리뷰·머지)를 엮는다. 도구가 없을 때 graceful하게 통과(빈 스캐폴드에서도 안 깨짐)하도록 모든 스크립트를 방어적으로 작성한다.

**Tech Stack:** Claude Code v2.1.168, Spec Kit(specify-cli), Bash, GitHub Actions, GitHub CLI(gh, 설치 필요), jq, Node 20(npx로 prettier/eslint/tsc), Tavily MCP(선택).

---

## 0. 결정·전제 (구현 전 합의)

- **타깃 디렉토리:** `/home/siusiu/claude_auto/auto-dev-env/` (독립 git repo, 재사용 템플릿). 작업 루트 `/home/siusiu/claude_auto/.claude/`(세션 스킬)는 건드리지 않는다.
- **배포(CD)·`/deploy` 글루 = 보류.** 본 계획은 프론트→SDD→검증→CI→리뷰·머지까지.
- **gh 미설치:** 백스테이지 스크립트/워크플로는 작성하되, 실행은 `scripts/setup.sh`가 gh 설치·`gh auth login`을 안내. 미설치 시에도 다른 레이어는 동작.
- **로컬 lint/format/typecheck:** 전역 미설치 → `npx --no-install`로 프로젝트 devDependency가 있을 때만 실행, 없으면 건너뜀.
- **성숙도/정확도 우려는 무시(사용자 방침), 구현 가능성·동작 우선.**

## 1. 타깃 구조 (이 트리를 만든다)

```
auto-dev-env/
├── .claude/
│   ├── settings.json                      # 권한 plan + hooks 3종
│   ├── agents/
│   │   ├── pm-researcher/AGENT.md          # 프론트: 시장조사→PRD
│   │   └── code-reviewer/AGENT.md          # 백: 코드리뷰
│   └── commands/
│       └── market-spec.md                  # 프론트 슬래시명령
├── .specify/memory/constitution.md         # 헌법(시드; specify init이 덮어쓸 수 있음)
├── .github/workflows/
│   ├── ci.yml                              # build+test+lint
│   ├── claude-issue-to-pr.yml              # 이슈→PR
│   ├── pr-review.yml                       # PR 자동리뷰
│   └── auto-merge.yml                      # 승인+저위험 → auto-merge
├── scripts/
│   ├── setup.sh                            # 부트스트랩(specify/gh/chmod)
│   ├── end-of-turn-check.sh                # Stop hook: false-green 차단(exit 2)
│   ├── format-lint.sh                      # PostToolUse hook: 포맷/린트
│   ├── security-check.sh                   # PreToolUse hook: 위험명령 차단
│   ├── sdd-headless.sh                     # 글루#1: 헤드리스 SDD 체이닝
│   ├── pr-review-merge.sh                  # 백: gh 리뷰+조건부 머지
│   └── ralph.sh                            # 장기/거짓완료 방지 루프
├── input/.gitkeep                          # /market-spec 산출물 위치
├── .mcp.json                               # Tavily MCP(선택)
├── CLAUDE.md                               # 프로젝트 규칙/living plan
├── .gitignore
└── README.md                              # 사용법
```

## 2. 공유 계약 (모든 병렬 에이전트 공통 준수)

- 경로/파일명은 위 트리 그대로. hook은 `$CLAUDE_PROJECT_DIR/scripts/<name>.sh` 호출.
- 스크립트는 `#!/usr/bin/env bash` + `set` 가드 + **도구 부재 시 graceful 통과**. 단 `end-of-turn-check.sh`만 실패 시 `exit 2`.
- 한국어 주석. 비밀키는 하드코딩 금지(`${ENV}` 참조).
- 각 에이전트는 **자기 파일만** Write(서로 충돌 없음). 디렉토리는 Write가 자동 생성.

---

## 3. 병렬 배치 (Wave A: T1~T19 동시 실행)

### T1: `.claude/settings.json`
```json
{
  "permissions": { "defaultMode": "plan" },
  "hooks": {
    "PostToolUse": [
      { "matcher": "Write|Edit|MultiEdit",
        "hooks": [ { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR/scripts/format-lint.sh\" \"$CLAUDE_TOOL_INPUT_FILE_PATH\"" } ] }
    ],
    "Stop": [
      { "hooks": [ { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR/scripts/end-of-turn-check.sh\"", "timeout": 300 } ] }
    ],
    "PreToolUse": [
      { "matcher": "Bash",
        "hooks": [ { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR/scripts/security-check.sh\"" } ] }
    ]
  }
}
```
검증: `jq . .claude/settings.json`

### T2: `scripts/end-of-turn-check.sh` (false-green 차단의 핵심)
```bash
#!/usr/bin/env bash
# Stop hook: typecheck/lint/test 실패 시 exit 2로 '완료'를 차단(거짓완료 방지).
set -uo pipefail
cd "${CLAUDE_PROJECT_DIR:-.}"
fail=0; note(){ echo "[end-of-turn-check] $*" >&2; }
if [ -f package.json ]; then
  if jq -e '.scripts.typecheck' package.json >/dev/null 2>&1; then npm run -s typecheck || { note "typecheck 실패"; fail=1; }
  elif [ -f tsconfig.json ]; then npx --no-install tsc --noEmit 2>/dev/null && : || true; fi
  jq -e '.scripts.lint' package.json >/dev/null 2>&1 && { npm run -s lint || { note "lint 실패"; fail=1; }; }
  jq -e '.scripts.test' package.json >/dev/null 2>&1 && { npm test --silent || { note "test 실패"; fail=1; }; }
fi
[ "$fail" -ne 0 ] && { note "검증 실패 — 완료하지 말고 수정"; exit 2; }
exit 0
```
검증: `bash -n scripts/end-of-turn-check.sh`

### T3: `scripts/format-lint.sh`
```bash
#!/usr/bin/env bash
# PostToolUse: 편집파일 포맷/린트(있을 때만). 절대 차단하지 않음.
set -uo pipefail
f="${1:-}"; [ -z "$f" ] || [ ! -f "$f" ] && exit 0
case "$f" in *.ts|*.tsx|*.js|*.jsx|*.json|*.css|*.md) npx --no-install prettier --write "$f" >/dev/null 2>&1 || true ;; esac
case "$f" in *.ts|*.tsx|*.js|*.jsx) npx --no-install eslint --fix "$f" >/dev/null 2>&1 || true ;; esac
exit 0
```
검증: `bash -n scripts/format-lint.sh`

### T4: `scripts/security-check.sh`
```bash
#!/usr/bin/env bash
# PreToolUse(Bash): 위험 명령 차단(exit 2). stdin=JSON.
set -uo pipefail
cmd="$(cat | jq -r '.tool_input.command // empty' 2>/dev/null)"; [ -z "$cmd" ] && exit 0
for p in 'rm[[:space:]]+-rf[[:space:]]+/' 'mkfs' 'dd[[:space:]]+if=' '>[[:space:]]*/dev/sd' \
         'git[[:space:]]+push.*--force.*\b(main|master)\b' 'curl[^|]*\|[[:space:]]*(sudo[[:space:]]+)?(ba)?sh' \
         'chmod[[:space:]]+-R[[:space:]]+777[[:space:]]+/'; do
  printf '%s' "$cmd" | grep -Eq "$p" && { echo "[security-check] 차단: $p" >&2; exit 2; }
done
exit 0
```
검증: `bash -n scripts/security-check.sh`

### T5: `.mcp.json`
```json
{
  "mcpServers": {
    "tavily": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "tavily-mcp@latest"],
      "env": { "TAVILY_API_KEY": "${TAVILY_API_KEY}" }
    }
  }
}
```
검증: `jq . .mcp.json` (키 없으면 비활성; 프론트는 내장 WebSearch로 대체 가능)

### T6: `.claude/agents/pm-researcher/AGENT.md` (프론트)
```markdown
---
name: pm-researcher
description: 아이디어를 받아 시장수요·경쟁사·규모를 조사하고 PM 관점의 테스트가능 PRD 초안을 input/spec-draft.md에 작성. "시장조사/PRD/명세초안/만들 가치" 요청 시.
tools: Read, Grep, Glob, WebSearch, WebFetch, Write
model: opus
---
You are a senior Product Manager + market analyst.
1. 시장 수요·검증: WebSearch/WebFetch로 수요신호·경쟁제품·가격 조사.
2. 경쟁 구도: 경쟁자 3~5곳 기능·가격·차별점 표.
3. 규모: TAM/SAM/SOM 개략(가정 명시). 가능하면 startup-business-analyst 스킬 활용.
4. PRD를 input/spec-draft.md에 작성: 문제/목표·타깃·기능(P0~P3)·테스트가능 요구(EARS When/While/If…the system shall…)·비목표·리스크/가정·성공지표.
규칙: 코드 작성 금지(명세 단계). 수치/주장에 출처·가정 병기. 산출물은 SDD specify 입력이 됨.
```

### T7: `.claude/commands/market-spec.md` (프론트 슬래시명령)
```markdown
---
description: 아이디어 한 줄 → 시장조사·검증 → input/spec-draft.md(PRD) 생성
argument-hint: "[제품 아이디어]"
allowed-tools: Read, Write, WebSearch, WebFetch, Glob, Grep, Task
---
# 시장조사 → PM 명세 (프론트스테이지)
아이디어: $ARGUMENTS

1. pm-researcher 서브에이전트(또는 병렬 리서치 3개: 수요·경쟁사·규모)를 디스패치.
2. 가능 시 startup-business-analyst:market-sizing-analysis / :competitive-landscape / deep-research 스킬 활용.
3. 결과 종합 → input/spec-draft.md 에 PRD 작성(문제·타깃·기능 P0~P3·EARS 요구·비목표·리스크·성공지표).
4. 마지막에 안내 출력: 다음 단계 → /speckit.specify 또는 scripts/sdd-headless.sh input/spec-draft.md
주의: 코드 금지(명세 단계), 출처/가정 병기.
```

### T8: `.specify/memory/constitution.md` (시드)
9개 원칙(시드): Library-First, Test-First(통합/계약 테스트 우선), Simplicity(YAGNI), Explicit-Contracts(API 계약 명시), No-Silent-Errors(에러 숨김 금지), Security-by-Default, Observability, False-Green-Forbidden(테스트 삭제·하니스 탈출 금지), Complexity-Tracking(예외는 정당화 기록). 상단에 "이 파일은 시드이며 `specify init`/`/speckit.constitution`이 갱신할 수 있음" 명시.
검증: 파일 존재 + 9개 항목.

### T9: `.claude/agents/code-reviewer/AGENT.md` (백)
```markdown
---
name: code-reviewer
description: 변경 코드를 보안·정확성·테스트·가독성 관점에서 검토하고 심각도별 보고. PR/diff 리뷰 시.
tools: Read, Grep, Glob, Bash
model: sonnet
---
You are a senior code reviewer.
1. git diff(지정 범위 또는 main...HEAD)로 변경 확인.
2. 점검: 보안(인젝션·시크릿·권한상승), 정확성/엣지케이스, 테스트 커버리지, 가독성/네이밍, 에러처리(silent suppression 금지).
3. 심각도(Critical/High/Med/Low)별 file:line 보고.
4. 판정: Ready to Merge / Needs Attention / Needs Work.
특히 false-green(테스트 삭제·sys.exit(0)·하니스 탈출) 흔적을 주시.
```

### T10: `scripts/pr-review-merge.sh` (백: 리뷰+조건부 머지)
```bash
#!/usr/bin/env bash
# 백스테이지: PR 헤드리스 리뷰 + 저위험+통과 시 승인·auto-merge.
# 사용: scripts/pr-review-merge.sh <PR번호/URL>  (전제: gh 인증, branch protection, Allow auto-merge)
set -euo pipefail
PR="${1:?PR 번호/URL 필요}"
command -v gh >/dev/null || { echo "gh 필요(scripts/setup.sh 참고)"; exit 1; }
gh pr diff "$PR" | claude -p --max-turns 3 \
  "이 PR diff를 보안·정확성·테스트 관점에서 리뷰. 마지막 줄에 'VERDICT: READY' 또는 'VERDICT: BLOCK'." \
  > /tmp/pr-review-out.txt || true
cat /tmp/pr-review-out.txt
adds="$(gh pr view "$PR" --json additions -q .additions 2>/dev/null || echo 9999)"
if grep -q 'VERDICT: READY' /tmp/pr-review-out.txt && [ "${adds:-9999}" -lt 50 ]; then
  echo "저위험+통과 → 승인 및 auto-merge"; gh pr review "$PR" --approve; gh pr merge "$PR" --auto --squash
else
  echo "조건 미충족 → 사람 리뷰 라우팅"
fi
```
검증: `bash -n scripts/pr-review-merge.sh`

### T11: `.github/workflows/pr-review.yml`
```yaml
name: PR Review
on: { pull_request: { types: [opened, synchronize] } }
permissions: { contents: read, pull-requests: write }
jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }
      - uses: anthropics/claude-code-action@v1
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
          prompt: |
            이 PR을 보안·정확성·테스트·가독성 관점에서 리뷰하고 발견을 PR 리뷰 코멘트로 게시(심각도 표기).
```

### T12: `.github/workflows/auto-merge.yml`
```yaml
name: Auto-merge (approved, low-risk)
on: { pull_request_review: { types: [submitted] } }
permissions: { contents: write, pull-requests: write }
jobs:
  auto-merge:
    if: github.event.review.state == 'approved'
    runs-on: ubuntu-latest
    steps:
      - env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          PR: ${{ github.event.pull_request.html_url }}
          ADDS: ${{ github.event.pull_request.additions }}
        run: |
          if [ "${ADDS:-9999}" -lt 50 ]; then gh pr merge --auto --squash "$PR";
          else echo "변경 큼 → 자동머지 보류"; fi
```
검증: branch protection(required CI+1 approval)+Allow auto-merge 전제 주석.

### T13: `.github/workflows/ci.yml`
```yaml
name: CI
on:
  push: { branches: [main] }
  pull_request: { types: [opened, synchronize, reopened] }
jobs:
  build-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: "20" }
      - run: if [ -f package-lock.json ]; then npm ci; else npm i --no-audit --no-fund || true; fi
      - run: npm run -s lint --if-present
      - run: npm run -s typecheck --if-present
      - run: npm test --if-present
```

### T14: `.github/workflows/claude-issue-to-pr.yml`
```yaml
name: Claude Issue to PR
on: { issue_comment: { types: [created] } }
permissions: { contents: write, pull-requests: write, issues: write, id-token: write }
jobs:
  claude:
    if: contains(github.event.comment.body, '@claude')
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }
      - uses: anthropics/claude-code-action@v1
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
          trigger_phrase: "@claude"
          claude_args: "--max-turns 8"
          prompt: |
            트리거된 이슈를 읽고 새 브랜치에 구현·커밋하고 PR을 연다. 불명확/과대하면 명확화 코멘트.
```

### T15: `scripts/sdd-headless.sh` (글루#1)
```bash
#!/usr/bin/env bash
# 헤드리스 SDD 체이닝: input/spec-draft.md → speckit 단계 무인 실행(게이트1 직전까지).
set -euo pipefail
IDEA_FILE="${1:-input/spec-draft.md}"
[ -f "$IDEA_FILE" ] || { echo "$IDEA_FILE 없음 — /market-spec로 먼저 생성"; exit 1; }
IDEA="$(cat "$IDEA_FILE")"; A=(--permission-mode acceptEdits)
run(){ echo ">>> $1"; claude -p "$1" "${A[@]}" --max-turns "${2:-12}"; }
run "/speckit.constitution 코드품질·테스트우선·보안·성능 원칙" 8
run "/speckit.specify $IDEA" 10
run "/speckit.clarify" 6
run "/speckit.plan 기존 스택 유지, 표준 구조" 10
run "/speckit.tasks" 8
echo ">>> /speckit.analyze"; claude -p "/speckit.analyze" --permission-mode plan --max-turns 6
echo "== 게이트1: plan/tasks 사람 승인 후 구현 =="
echo "다음: claude -p \"/speckit.implement\" --allowedTools Edit \"Bash(npm test)\" --max-iterations 20"
```
검증: `bash -n scripts/sdd-headless.sh`

### T16: `scripts/ralph.sh`
```bash
#!/usr/bin/env bash
# 거짓완료 방지: '완료' 주장해도 N회 재투입해 재확인.
set -uo pipefail
TASK="${1:?작업 설명 필요}"; MAX="${2:-5}"
for i in $(seq 1 "$MAX"); do
  echo "=== Ralph $i/$MAX ==="
  out="$(claude -p "$TASK 진행. 모든 테스트 통과+요구 충족 시에만 마지막 줄에 정확히 DONE 출력." \
        --permission-mode acceptEdits --allowedTools Edit "Bash(npm test)" --max-turns 20 2>&1)" || true
  echo "$out" | tail -5
  echo "$out" | tail -3 | grep -q '\bDONE\b' && { echo "완료확인($i)"; exit 0; }
done
echo "MAX 도달 — 사람 점검"; exit 1
```
검증: `bash -n scripts/ralph.sh`

### T17: `scripts/setup.sh`
```bash
#!/usr/bin/env bash
# 부트스트랩: Spec Kit 설치/초기화, gh 안내, 실행권한.
set -euo pipefail
cd "$(dirname "$0")/.."
echo "== Spec Kit =="; uv tool install specify-cli --from git+https://github.com/github/spec-kit.git || true
specify version 2>/dev/null || echo "specify 확인 실패(uv 경로 확인)"
[ -d .specify/templates ] || specify init . --integration claude --force || true
echo "== chmod =="; chmod +x scripts/*.sh
echo "== gh =="; command -v gh >/dev/null && gh --version | head -1 || echo "gh 미설치 — 백스테이지에 필요. https://cli.github.com 후 'gh auth login'"
cat <<'EOF'
== 다음 ==
export ANTHROPIC_API_KEY=...   # 헤드리스/CI
export TAVILY_API_KEY=...       # 선택(리서치 MCP)
프론트: claude → /market-spec "만들 것"
SDD:    scripts/sdd-headless.sh input/spec-draft.md
백:     PR 후 pr-review.yml + auto-merge.yml (branch protection 필요)
EOF
```
검증: `bash -n scripts/setup.sh`

### T18: `CLAUDE.md`
내용: 프로젝트 개요(자동 개발환경), 4레이어 파이프라인 그림, **2-게이트(계획승인·배포승인)**, **false-green 금지 규칙**(Stop 훅 exit 2), 디렉토리 가이드, 커밋 규칙(의미단위·소단위), "blind merge 금지".

### T19: `README.md` + `.gitignore` + `input/.gitkeep`
- README: 한 줄 소개, 전체 파이프라인, 전제(claude/uv/gh/keys), 사용 흐름(setup→market-spec→sdd-headless→implement→PR→리뷰/머지), 2-게이트, **배포는 보류** 명시.
- `.gitignore`: `node_modules/`, `.env*`, `input/spec-draft.md`(선택), `*.log`, `.claude/worktrees/`.
- `input/.gitkeep`: 빈 파일.

---

## 4. 검증 (Wave B: 순차, Wave A 완료 후 메인이 수행)

- **V1 디렉토리/파일 존재:** 트리의 모든 파일 생성 확인.
- **V2 JSON 유효:** `jq . .claude/settings.json && jq . .mcp.json`
- **V3 Bash 문법:** 모든 `scripts/*.sh`에 `bash -n`. 통과 후 `chmod +x scripts/*.sh`.
- **V4 YAML 유효:** `.github/workflows/*.yml` — `python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" <f>` (PyYAML 있으면) 또는 들여쓰기 육안.
- **V5 frontmatter:** AGENT.md/market-spec.md/constitution.md 형식 확인.
- **V6 git init:** `git init`, 첫 커밋 `chore: scaffold auto-dev-env`.
- **V7 스모크:** `scripts/end-of-turn-check.sh`가 빈 프로젝트에서 exit 0(graceful) 확인; `security-check.sh`에 `rm -rf /` 모의 입력 → exit 2 확인.

## 5. 실행 모델 (병렬)

- **Wave A (동시):** T1~T19 = **19개 서브에이전트**가 각자 자기 파일만 Write. 공유 계약(§2)+각 태스크의 완성 내용을 그대로 사용. 충돌 없음.
- **Wave B (순차, 메인):** V1~V7 검증·chmod·git init.

## 6. 보류·후속 (이번 범위 밖)

- 배포(CD): `/deploy` 글루, deploy.yml, 카나리/롤백 — 배포 타깃 결정 후.
- 실제 Spec Kit `specify init` 실행 결과 검증(키/네트워크 필요) — setup.sh로 사용자가 실행.
- gh 설치·인증·branch protection 설정 — 백스테이지 실가동 시.
- 데모 앱으로 전 구간 end-to-end 실증(option b).
