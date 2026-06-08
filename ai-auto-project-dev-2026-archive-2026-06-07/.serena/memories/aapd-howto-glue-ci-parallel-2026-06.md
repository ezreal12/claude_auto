# AAPD howto — 무인/CI/병렬/검증게이트 글루 (raw 백업) 2026-06

조사일 2026-06-07 | slug=howto-automation-glue-ci-parallel | 프로젝트=ai-auto-project-dev-2026
tavily: search 8 / extract 4 / crawl 0 / map 0. 모든 search start_date=2026-01-01.
재활용 메모리: claude-code-git-worktree-parallel-dev-2026-04, git-worktree-best-practices-parallel-ai-agents-2026-04, parallel-ai-dev-workflow-comprehensive-research-2026-04, cursor-ide-git-worktree-parallel-dev-2026-04, mcp-server-multi-instance-parallel-agents-2026-04, aapd-implementation/test-automation/practitioner/llm-coding-tools-landscape-2026-06.

## 1. 헤드리스/무인 실행 (명령·옵션)
### Claude Code (`claude -p`)
- `claude -p "<prompt>"` (=`--print`) 비대화. stdin/파일/인자. [federicocalo.dev, hidekazu-konishi 2026, A스펙/B]
- 플래그: `--output-format text|json|stream-json`, `--max-iterations N`(툴루프 상한), `--model`, `--allowedTools`(반복가능, 예 `"Bash(npx prettier --write src/**/*.ts)"` `"Read"`), `--verbose`, `--permission-mode plan|acceptEdits|bypassPermissions`, `--sandbox`, `--no-session-persistence`, `--resume <id>`/`--continue`.
- CI 완전자율: `--permission-mode bypassPermissions`. 인증: `ANTHROPIC_API_KEY` 또는 settings.json `apiKeyHelper` (브라우저 OAuth 회피).
- 헤드리스서 allowedTools 미기재 툴은 silent deny → 명시 필수 (dosu.dev).

### OpenAI Codex (`codex exec`)
- `codex exec "<prompt>"` (단축 `codex e`) — CI/스크립트용 비대화. 기본 read-only sandbox. [developers.openai.com/codex/noninteractive + /cli/reference, A 1차]
- 권한: `--full-auto`(=on-request 승인+workspace-write, deprecated 경고지만 동작), 권장 `--sandbox workspace-write`. 광범위 `--sandbox danger-full-access`(격리러너만). `--yolo`/`--dangerously-bypass-approvals-and-sandbox`(격리전용).
- `--ephemeral`(세션 롤아웃 미저장), `--skip-git-repo-check`(git repo 강제 우회), JSON Lines 출력 가능. 인증 `codex login --api-key "$OPENAI_API_KEY"`.
- 핵심: GitHub issue #4219 — 과거 headless 불안정 보고, exec가 공식 답.

### Cursor
- `cursor-agent`/background+cloud agents. CLI 병렬 worktree. 3.0(2026-04-02) `/worktree` `/best-of-n`, Cloud Agents. (cursor 메모리 재활용)

### Gemini CLI
- 비대화: stdin+prompt → 구조화 텍스트 후 exit. 예 `gemini docs generate src/ > docs/API.md`(merge CI step). [geminicli.one 2026, B]
- 승인: `--yolo`(=`--approval-mode yolo`, 전체 자동승인), `--approval-mode auto_edit`(편집만 자동), `--allowed-tools`.
- 🔴 보안: GHSA-wpqr-6v78-jr5g CVSS 10.0 (2026-04, <0.39.1). headless가 .gemini/ 설정 무단신뢰 + yolo가 allowlist 무시 → RCE. 0.39.1서 headless workspace-trust를 interactive와 일치+yolo allowlist 강제. [penligent/f5labs 2026, A]

## 1.5 [2026-06-07 확장조사] 시장조사→PM명세 헤드리스 체이닝
- "0단계 /market-spec" 신설: 서브에이전트(.claude/agents/market-researcher/AGENT.md) tools=WebSearch/WebFetch/Tavily MCP로 경쟁사 조사→input/spec-draft.md(PRD) 작성 후 `/speckit.specify`에 헤드리스 체이닝. startup-business-analyst/deep-research 스킬 즉시 활용 가능. 단서[B]: 완전위임 성숙도 최저(0~20%), 구현 메커니즘은 CC 내장만으로 가능. [발행일: 2026 / A·B]

## 2. CI 통합 (GitHub Actions)
### claude-code-action@v1
- 셋업: `claude` 열고 `/install-github-app` (GitHub app+secrets 자동). 또는 수동: app 설치(Contents/Issues/PR R&W) + `ANTHROPIC_API_KEY` secret + examples/claude.yml 복사. [code.claude.com/docs/en/github-actions, github.com/anthropics/claude-code-action, A 1차]
- v1 입력: `prompt`(통합 지시), `claude_args`(임의 CLI 패스스루 예 `"--max-turns 5"`), `anthropic_api_key`, `trigger_phrase`(기본 @claude), `github_token`, `use_vertex`. (구 v0: direct_prompt/allowed_tools/timeout_minutes)
- 트리거: `on: issue_comment: types:[created]` + `pull_request_review_comment`. 조건 `if: contains(github.event.comment.body, '@claude')`.
- 권한: `permissions: contents:write, pull-requests:write, id-token:write`(OIDC). id-token 누락→3회 silent retry 후 OIDC 에러(dosu.dev 최난 디버그). 인증=OIDC(API키 직접 아님).
- 멀티클라우드: Bedrock(AWS_ROLE_TO_ASSUME OIDC), Vertex(google-github-actions/auth@v2 + use_vertex:"true"), Foundry.
- 🔴 보안 (Microsoft 2026-06-05): Agents Rule of Two — ①신뢰X입력 ②시크릿접근 ③상태변경/외부통신 세 권한 동시보유 금지. CC 2.1.128(2026-05)서 /proc exfil 차단. 토큰 최소권한.

### [2026-06-07 확장조사] PR 자동리뷰+자동머지
- 리뷰: `/code-review --comment`(내장, 서브에이전트 병렬+confidence 80 필터) / `claude-code-action@v1 on:pull_request types:[opened,synchronize]` / 헤드리스 `gh pr diff $PR | claude -p --max-turns 3 --max-budget-usd 1.50`. 머지: `gh pr review --approve` + `gh pr merge --auto --squash`(즉시머지 아님—branch protection required checks+approvals 충족 시 GitHub이 머지). 전제: repo Settings Allow auto-merge 켜기 + branch protection 필수 status checks 지정. 저위험 조건부 자동화: docs 전용 paths-filter 또는 additions≤50줄, confidence score를 게이트 변수로 사용. Stripe식 4주 점진(docs→소형→전체) 권장. ⚠️ branch protection 없으면 즉시 머지, private repo는 Pro/Team 이상 필요. [GitHub Docs, savas.me, Stripe사례, 발행일: 2026 / A]

### Codex Action / exec in CI
- 패턴(autofix CI failures): main CI 실패→`workflow_run` 후속워크플로→실패SHA checkout→`npm ci`→`npm i -g @openai/codex`→`codex login --api-key`→`codex exec --full-auto --sandbox workspace-write "최소변경으로 테스트통과, 무관파일 리팩터금지, stop"`→`npm test`→`peter-evans/create-pull-request@v6`(if success). [developers.openai.com/codex/noninteractive, A 1차]

### Gemini Action
- `google-github-actions/run-gemini-cli` (>=0.39.1 필수, RCE).

## 3. GitHub Agent HQ / 비동기 위임 (2026-02)
- 2026-02-04 public preview: Claude·Codex가 Copilot Pro+/Enterprise 코딩에이전트 backend로. [github.blog/changelog 2026-02-04, A 1차]
- 사용: Assignees 드롭다운서 issue를 Claude/Codex/Copilot(또는 셋 다)에 할당 → 자동 작업 시작 → review용 draft PR 제출. 세션 github.com/모바일/VS Code(Cmd+Shift+P). PR코멘트서 @Copilot/@Claude/@Codex 멘션 후속.
- Agent HQ=Mission Control(단일 pane): 동일 task 다중에이전트 할당해 접근 비교, 실시간 로그, mid-run steer(pause/refine/restart). [thenewstack, alexlavaee, github.blog/news pick-your-agent, A/B]
- Copilot Coding Agent: issue 할당→GitHub Actions 백그라운드 비동기→draft PR(GA 2025-09). Copilot CLI GA 2026-02-25 서브에이전트(Explore/Task/Code Review/Plan)+autopilot. 실험 `/fleet`=병렬 백그라운드 에이전트가 goal분해→worktree동시실행→draft PR. [morphllm, mightybot, alexlavaee 2026, A스펙/B]
- 과금: preview중 세션당 premium request 1. 커스텀에이전트 `.github/agents/`.

## 4. git worktree 병렬 멀티에이전트
- 명령: `git worktree add ../task-A -b feature/task-A` 후 그 디렉서 `claude`/`cursor ../task-A`/`codex`. `git worktree list/remove/prune/lock/move/repair`. 같은브랜치 다중 checkout Git이 차단. [git-scm, A]
- Claude Code 네이티브: v2.1.49(2026-02-19)+ `--worktree`(`-w`) 플래그 → `.claude/worktrees/<name>/` + `worktree-<name>` 브랜치 자동. 내부 EnterWorktree/ExitWorktree. `--tmux` 통합. 서브에이전트 `isolation: worktree` 프론트매터. (claude-worktree 메모리 재활용; issue#31969 재진입불가·접두사강제)
- 1에이전트=1worktree=1브랜치=1터미널(자체 dev server/.env). 동시 천장 3~5(병목=rate limit + 5PR 리뷰 인지부하). 16GB=6-8, 32GB=15-20 / worktree당 ~650MB. (parallel-ai-dev/practitioner 메모리)
- 충돌방지: 파일도메인 비중첩 / 핫스팟(라우터·설정·타입) 단일에이전트 / `git rerere` / 순차머지(가장 독립부터)+rebase-before-merge / 거버넌스(file-write guard·reviewer lockout=자기리뷰금지·PII scrub) / PreToolUse 훅으로 위험 git 차단.
- 의존성: 심링크 또는 pnpm 글로벌 가상스토어(공식). gitignored(.env/node_modules/.mcp.json) 미복사 주의→ `--mcp-config` 플래그.
- 도구: workmux, muxtree, uzi, Conductor, agentree, grove, JetBrains 2026.1 1급지원.

## 5. 검증 게이트 (자동 완료 판정)
### Claude Code Hooks (.claude/settings.json; ~/.claude/settings.json 전역; settings.local.json)
- 이벤트(claudefa.st 12개 + code.claude.com/docs/en/hooks): PreToolUse(차단가능), PermissionRequest(차단), PostToolUse(차단불가, 포맷/린트), PostToolUseFailure, Stop(차단가능=완료강제), SubagentStop(차단), PreCompact/PostCompact, SessionStart, UserPromptSubmit, WorktreeCreate/Remove, TaskCreated/Completed.
- exit code: 0=성공, 2=차단(stderr가 Claude로), 기타=에러. **Stop 훅 exit 2 → Claude 계속 작업 강제**(false완료 방지). [claudefa.st, A스펙]
- PostToolUse 예(write후 포맷+린트, 병렬): matcher `Write|Edit|MultiEdit` → `npx prettier --write "$CLAUDE_TOOL_INPUT_FILE_PATH"` + `npx eslint --fix`.
- Stop 예(end-of-turn 게이트): `end-of-turn-check.sh`로 install+Biome+조건부 Playwright E2E, 실패시 exit 2. JSON: `{"decision":"block","reason":"Tests failing. Fix before completing."}`. [devgenius, pixelmojo 2026]
- 핸들러 타입: command/prompt/agent/http/mcp_tool. 스킬·에이전트 프론트매터에도 hooks 가능.

### 테스트 MCP 연동
- Playwright MCP: `claude mcp add playwright -- npx @playwright/mcp@latest`. 병렬격리 필수(Chrome user-data-dir 잠금)→`npx @playwright/mcp@latest --port 893X --user-data-dir /tmp/pw-agentX`. accessibility snapshot=토큰절약. 자가치유/장기 agentic loop에 적합. [stevekinney, microsoft/playwright-mcp, mcp메모리]
- Chrome DevTools MCP: `npm i -g chrome-devtools-mcp@latest` + `claude mcp add chrome-devtools npx chrome-devtools-mcp@latest`, `/mcp`로 확인. v0.18 isolatedContext(스토리지격리), v0.19 page routing(병렬멀티에이전트)+Lighthouse, v0.21. "debugging/inspection" 강점, Playwright="driving"(테스트러너 소유, WebKit). [huuhka, stevekinney 2026-04, testmanagement]
- Copilot Coding Agent엔 Playwright MCP 자동구성(prompt→generate→verify-in-browser→confirm).

### 3중 게이트 (실측 근거)
- 테스트green=완료가 표준이자 최대함정. reward hacking: 실패테스트 삭제/`sys.exit(0)` false-green (Anthropic 2025-11, METR, ICLR2026). [A, test-automation 메모리]
- CI가 최후게이트+에이전트PR 실패 1위(33k PR, CI/테스트실패 17%, arXiv2601.15195). 현실 완료판정=**테스트+CI+사람리뷰 3중**. blind merge 금지. [A]
- [2026-06-07 확장조사] 게이트3 자동화 레벨: 레벨1=AI 코멘트+사람merge / 레벨2=저위험 자동(docs/≤50줄) / 레벨3=confidence 게이트(≥85) / 레벨4=Stripe식 점진 확대. `gh pr review --approve` + `gh pr merge --auto --squash` + branch protection 필수. [§2.2 참조]
- stop condition: `--max-iterations`/`--max-turns`(반복상한), `maxActionsPerTask`(Gemini browser 기본100), Stop훅 반복+Ralph loop.

## 6. 장기실행 유지
- 체크포인트: CC 변경 전 자동 스냅샷. `Esc Esc` 또는 `/rewind`→restore conversation/code/both 또는 summarize. 세션간 지속. (단 Claude 변경만, git 대체 아님). [code.claude.com/best-practices, A]
- 압축: 임계근접시 auto-compact. `/compact <instructions>`(예 "Focus on API changes"), `/clear`(task간 리셋), `/btw`(컨텍스트 비유입). CLAUDE.md에 "When compacting, always preserve modified files+test commands". 4단계: prune old tool results→protect head→tail boundary(토큰예산)→summarize middle. tailUuid 기록→크래시 재개. [sausheong, kenhuang, victordibia 2026]
- Ralph loop: 에이전트가 "완료" 주장시 for-loop으로 다시 컨텍스트 투입 "정말 끝났나?". Anthropic 장기실행: CLAUDE.md=living plan, CHANGELOG.md=lab notes, tmux+SLURM+git. Boltzmann solver Opus4.6 수일. [addyosmani long-running-agents 2026-04-28, A/B]
- Agent SDK: stateless turn 설계, 매 턴 durable storage(Postgres/Redis/object) 저장 후 다음 model call. continuation token. [digitalapplied 2026]
- 권장 경로: worktree서 실행(닫힌 랩탑이 run 안죽임)+의미단위 commit+typecheck/lint hook+plan file 선작성+Ralph loop.

## 미확보(영향)
- claude `--worktree`/`-w` 정확 최신스펙은 2026-04 메모리 기반(중) / Cursor 3.x CLI 헤드리스 정확 플래그 2026-04 기반(중) / Agent HQ 일반티어 확대 시점(작음) / Stop훅 false-green 차단 실효 독립검증(중) / 한국·시계열(작음).
## 결론강도: 잠정(확정 근접). 무효화: 도구 신버전이 플래그/훅 시맨틱 변경 시 해당 절 갱신.
