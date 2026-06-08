# Claude Code 자동화 완전 가이드 (2026-06 기준)

**버전**: Claude Code v2.1.168 (2026-06-07 기준)  
**목표**: "명세 → 설계 → 구현 → 테스트 → 완료"를 Claude Code로 **실제 구현할 수 있을 만큼** 구체적인 명령어·옵션·설정·예시

> **정확성 원칙**: 이 문서는 로컬 Claude Code를 `--help`, `.claude/` 구조, 설정 파일로 직접 introspection해서 작성했습니다.

---

## 1. 권한 모드 4종: 정의 및 활용

Claude Code는 **권한 모드(permission mode)**로 Claude가 자동 실행할 수 있는 도구의 범위를 제어합니다.

### 1.1 권한 모드 비교표

| 모드 | 자동 실행 가능 | 사용 사례 | CLI 진입 |
|------|--|--|--|
| **`default`** | 읽기만 | 초보자, 민감한 작업 | `Shift+Tab` (기본값) |
| **`acceptEdits`** | 읽기, 파일 편집, `mkdir/mv/cp` 등 | 코드 반복 작업 | `Shift+Tab` (순환) |
| **`plan`** | 읽기만 (계획 작성) | 변경 전 탐색 | `Shift+Tab` (순환) / `-p` |
| **`auto`** | 모든 도구 (분류기 검증) | 장기 작업, 프롬프트 감소 | 계정 요구 |
| **`dontAsk`** | 허용 규칙만 | 잠금 상태 CI | `--permission-mode dontAsk` |
| **`bypassPermissions`** | 모든 것 (검증 없음) | 격리된 컨테이너만 | `--permission-mode bypassPermissions` |

### 1.2 권한 모드 진입 방법

#### CLI에서 즉시 전환 (대화형)
```bash
# Shift+Tab으로 순환: default → acceptEdits → plan → (auto) → (bypassPermissions)
# 각 모드에서 Shift+Tab 다시 누르면 다음 모드로
```

#### 세션 시작 시 지정
```bash
# Plan 모드로 시작
claude --permission-mode plan

# Accept Edits로 시작
claude --permission-mode acceptEdits

# 비대화형 모드에서도 작동
claude -p "What changed?" --permission-mode plan
```

#### 기본값 설정 (settings.json)
```json
{
  "permissions": {
    "defaultMode": "acceptEdits"
  }
}
```

**적용 범위**:
- `~/.claude/settings.json` (모든 프로젝트)
- `.claude/settings.json` (이 프로젝트만)

### 1.3 각 모드의 동작 상세

#### `default` 모드
- Claude가 도구를 사용할 때마다 권한 프롬프트 표시
- **보호 경로** (`.git`, `.claude`, `.vscode` 등): 항상 프롬프트
- 민감한 작업이나 학습 단계에 권장

#### `acceptEdits` 모드
```bash
claude --permission-mode acceptEdits
```

자동 실행 가능:
- 파일 읽기
- 파일 편집 & 생성
- 안전한 Bash 명령:
  - `mkdir`, `touch`, `rm`, `rmdir`, `mv`, `cp`
  - 환경변수 접두사: `LANG=C`, `NO_COLOR=1`
  - 프로세스 래퍼: `timeout`, `nice`, `nohup`

프롬프트 필요:
- 보호 경로 쓰기
- 다른 모든 Bash 명령 (git push, npm test 등)
- 네트워크 요청

#### `plan` 모드
```bash
claude --permission-mode plan
# 또는 대화 중
/plan
```

동작:
1. Claude가 파일을 읽고 탐색
2. 변경 **계획**을 작성 (실행 안 함)
3. 승인 후 다음 모드로 전환
   - "승인하고 자동 편집" → `acceptEdits` 시작
   - "승인하고 각각 검토" → `default` 시작
   - "승인하고 자동 모드" → `auto` 시작

계획 편집:
```bash
Ctrl+G  # 텍스트 에디터에서 계획 편집 가능
```

기본값으로 설정:
```json
{
  "permissions": {
    "defaultMode": "plan"
  }
}
```

#### `auto` 모드 (고급)

요구 사항:
- Claude Code v2.1.83+
- 클라우드 계정 (Team/Enterprise)
- 모델: Opus 4.6+, Sonnet 4.6+ (Haiku 미지원)
- 관리자가 Admin Settings에서 활성화

활성화:
```bash
claude --permission-mode auto
```

동작:
- 백그라운드 분류기가 각 도구 호출 검증
- 위험한 명령 차단:
  - `curl | bash` (코드 다운로드 실행)
  - 생산 배포
  - 대량 삭제
  - `main`으로 강제 푸시
- 신뢰 설정 활용 (`.claude/auto-mode-config.json`)

#### `dontAsk` 모드
```bash
claude --permission-mode dontAsk
```

비대화형 CI 파이프라인용:
- `permissions.allow` 규칙만 실행 (허용 목록)
- 그 외 모두 자동 거부
- 권한 프롬프트 없음

설정 예시:
```json
{
  "permissions": {
    "defaultMode": "dontAsk",
    "allow": [
      "Bash(npm test *)",
      "Bash(git add *)",
      "Bash(git commit *)",
      "Read",
      "Edit"
    ]
  }
}
```

#### `bypassPermissions` 모드 ⚠️
```bash
claude --permission-mode bypassPermissions
# 또는
claude --dangerously-skip-permissions
```

주의:
- **격리된 컨테이너/VM 내부에서만 사용**
- 모든 권한 검증 건너뜀
- 보호 경로도 확인 안 함
- `/` 또는 `~` 삭제는 여전히 프롬프트

관리자 차단:
```json
{
  "permissions": {
    "disableBypassPermissionsMode": "disable"
  }
}
```

---

## 2. Plan Mode 상세: 설계 → 승인 → 실행

### 2.1 Plan Mode 진입 3가지

#### 방법 1: 세션 시작 시
```bash
claude --permission-mode plan
```

#### 방법 2: 대화 중 명령
```
/plan
```

#### 방법 3: 단일 프롬프트에만 적용
```bash
/plan 이 기능 구현해줄래?
```

### 2.2 Plan Mode 워크플로우

```
┌─────────────────────────────────────┐
│ 1. Claude가 파일 읽기 & 탐색        │
│    (권한 프롬프트 같음: default)    │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│ 2. 계획 작성 (파일 수정 안 함)       │
│    - 수정할 파일 목록               │
│    - 각 변경의 이유                 │
│    - 구현 단계                      │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│ 3. "이 계획으로 진행?"             │
│    선택지:                          │
│    a) 승인 + acceptEdits로 실행     │
│    b) 승인 + default로 각 변경 검토 │
│    c) 승인 + auto 모드              │
│    d) 다시 계획 수정                │
│    e) Ctrl+G로 에디터에서 편집      │
└──────────────┬──────────────────────┘
               │
        ┌──────▼──────┐
        ▼             ▼
    [승인] 또는 [거부+수정]
```

### 2.3 기본값으로 설정

```json
{
  "permissions": {
    "defaultMode": "plan"
  }
}
```

---

## 3. Settings.json 전체 옵션: 권한, Hooks, 환경

### 3.1 설정 파일 계층 & 우선순위

| 우선순위 | 경로 | 범위 | 목적 |
|---------|------|------|------|
| 1 (최고) | `.claude/settings.local.json` | 이 프로젝트, 커밋 안 함 | 개인 secrets, 로컬 오버라이드 |
| 2 | `.claude/settings.json` | 이 프로젝트, 버전 관리 | 팀 규칙, 공유 설정 |
| 3 | `~/.claude/settings.json` | 모든 프로젝트 | 전역 기본값, MCP 연결 |
| 4 (최저) | Managed settings | 조직 전체 | 관리자 정책 |

### 3.2 권한 설정 (permissions)

```json
{
  "permissions": {
    "defaultMode": "acceptEdits",
    
    "allow": [
      "Bash(git add *)",
      "Bash(git commit *)",
      "Bash(npm test)",
      "Edit(*.ts)",
      "Edit(*.js)"
    ],
    
    "ask": [
      "Bash(npm run build)",
      "Bash(curl *)"
    ],
    
    "deny": [
      "Bash(rm -rf *)",
      "Bash(git push *)",
      "Agent(deploy-agent)"
    ],
    
    "additionalDirectories": [
      "/path/to/shared",
      "~/shared-docs"
    ]
  }
}
```

**권한 규칙 문법**:

```
Tool(pattern)
  도구: Bash, Edit, Read, Write, Glob, Grep, Agent, Skill, ...
  pattern: 명확한 문자열 또는 * 로 prefix 매칭
```

예시:
```json
"Bash(git *)"          // git으로 시작하는 모든 Bash
"Edit(*.ts|*.tsx)"     // .ts, .tsx 파일만 편집
"Agent(code-*)"        // code-로 시작하는 서브에이전트
"Skill(deploy *)"      // deploy로 시작하는 스킬
```

### 3.3 Hooks 설정

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "echo '사용자 입력 받음' >> /tmp/claude.log"
          }
        ]
      }
    ],
    
    "PreToolUse": [
      {
        "matcher": "Bash(git push *)",
        "hooks": [
          {
            "type": "command",
            "command": "./scripts/validate-push.sh",
            "timeout": 10
          }
        ]
      },
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "if": "Edit(*.md)",
            "command": "./scripts/lint-markdown.sh"
          }
        ]
      }
    ],
    
    "PostToolUse": [
      {
        "matcher": "Bash(npm test *)",
        "hooks": [
          {
            "type": "command",
            "command": "./scripts/report-test-results.sh"
          }
        ]
      }
    ]
  }
}
```

**Hook 이벤트 (실제 사용 가능한 것)**:
- `UserPromptSubmit`: 사용자가 프롬프트 입력 후
- `PreToolUse`: 도구 실행 전
- `PostToolUse`: 도구 실행 후
- `Stop`: Claude가 응답 완료
- `SessionStart`: 세션 시작
- `FileChanged`: 감시 파일 변경

**Hook 타입**:

1. **command**: Shell 명령 실행
   ```json
   {
     "type": "command",
     "command": "/path/to/script.sh",
     "args": ["arg1", "arg2"],  // 선택: exec form 활성화
     "shell": "bash"
   }
   ```

2. **http**: HTTP 요청
   ```json
   {
     "type": "http",
     "url": "http://localhost:8080/hooks",
     "headers": {"Authorization": "Bearer $TOKEN"},
     "allowedEnvVars": ["TOKEN"]
   }
   ```

3. **mcp_tool**: MCP 도구 호출
   ```json
   {
     "type": "mcp_tool",
     "server": "my-server",
     "tool": "validate",
     "input": {"file": "${tool_input.file}"}
   }
   ```

### 3.4 환경 변수

```json
{
  "env": {
    "DEBUG": "1",
    "CLAUDE_EFFORT": "high",
    "CLAUDE_CODE_FORK_SUBAGENT": "1",
    "NODE_ENV": "development"
  }
}
```

주요 변수:
- `CLAUDE_CODE_FORK_SUBAGENT=1`: 포크 모드 활성화
- `CLAUDE_CODE_ENABLE_AUTO_MODE=1`: 베드락/버텍스에서 auto 모드
- `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1`: 백그라운드 작업 비활성화
- `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=50`: 일찍 컴팩션 (50%)

### 3.5 MCP 서버 설정

```json
{
  "mcpServers": {
    "github": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"]
    },
    "postgres": {
      "type": "stdio",
      "command": "python",
      "args": ["-m", "mcp_server_postgres"],
      "env": {
        "DATABASE_URL": "$DATABASE_URL"
      }
    }
  }
}
```

### 3.6 기타 유용한 설정

```json
{
  "model": "claude-opus-4-8",
  "effortLevel": "high",
  "theme": "dark",
  "verbose": false,
  
  "skillOverrides": {
    "legacy-context": "name-only",
    "deploy": "off"
  },
  
  "maxSkillDescriptionChars": 1536,
  "skillListingBudgetFraction": 0.02,
  
  "cleanupPeriodDays": 30,
  
  "worktree": {
    "baseRef": "fresh"  // 또는 "head" for 현재 상태
  },
  
  "skipDangerousModePermissionPrompt": true
}
```

---

## 4. Hooks 완전 참고서: 이벤트, 매처, 예시

### 4.1 Hook 구조

```json
{
  "hooks": {
    "EventName": [
      {
        "matcher": "ToolName|pattern",  // 선택사항
        "if": "Bash(git *)",             // 선택: 권한 규칙 필터
        "hooks": [
          {
            "type": "command|http|mcp_tool|prompt|agent",
            "timeout": 600,
            "statusMessage": "검증 중..."
          }
        ]
      }
    ]
  }
}
```

### 4.2 주요 Hook 이벤트

#### PreToolUse: 도구 실행 전 검증
```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "if": "Bash(rm -rf *)",
        "hooks": [
          {
            "type": "command",
            "command": "bash -c 'echo \"정말 삭제할까요?\" && read -p \"y/n\" && [[ $REPLY == y ]] || exit 2'"
          }
        ]
      }
    ]
  }
}
```

**통과 시**: exit 0  
**차단 시**: exit 2

#### PostToolUse: 도구 실행 후 (예: 린트)
```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "./scripts/lint.sh ${file_path}",
            "timeout": 30
          }
        ]
      }
    ]
  }
}
```

#### Stop: Claude 응답 완료 후 검증
```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "npm test 2>&1",
            "timeout": 120
          }
        ]
      }
    ]
  }
}
```

**실제 패턴**: 테스트가 실패하면 exit 2로 Claude에게 피드백 전송

#### FileChanged: 특정 파일 감시
```json
{
  "hooks": {
    "FileChanged": [
      {
        "matcher": ".env|.env.local",
        "hooks": [
          {
            "type": "command",
            "command": "source .env && echo '환경 재로드됨'"
          }
        ]
      }
    ]
  }
}
```

#### SessionStart: 세션 초기화
```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup",
        "hooks": [
          {
            "type": "command",
            "command": "npm install"
          }
        ]
      }
    ]
  }
}
```

### 4.3 실제 자동화 예시: "코드 수정 후 자동 테스트 & 린트"

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit",
        "hooks": [
          {
            "type": "command",
            "command": "bash -c 'npm run lint:fix && npm test'",
            "timeout": 300,
            "statusMessage": "테스트 실행 중..."
          }
        ]
      }
    ]
  }
}
```

**동작**:
1. Claude가 파일 수정 (Edit 도구)
2. 즉시 Hook 실행
3. 린트 + 테스트 완료
4. 결과를 Claude에게 전달
5. 테스트 실패 시 Claude가 다시 수정

### 4.4 실제 자동화 예시: "완료 전 테스트 통과 필수"

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "bash -c 'npm test 2>&1 | tail -20'",
            "timeout": 300
          }
        ]
      }
    ]
  }
}
```

Hook 스크립트 (`./scripts/validate-tests.sh`):
```bash
#!/bin/bash
INPUT=$(cat)
TEST_OUTPUT=$(npm test 2>&1)

if echo "$TEST_OUTPUT" | grep -q "failed"; then
  echo "테스트 실패. 다시 수정해주세요:" >&2
  echo "$TEST_OUTPUT" | tail -50 >&2
  exit 2  # Claude에게 피드백 + 차단
else
  exit 0
fi
```

---

## 5. 서브에이전트 (Sub-agents): 전문화된 AI 워커

### 5.1 서브에이전트 개념

서브에이전트는 **독립 컨텍스트**에서 실행되는 전문화된 Claude:
- 자신의 시스템 프롬프트
- 제한된 도구 세트
- 독립 권한 모드
- 결과만 메인 대화로 반환

### 5.2 내장 서브에이전트

| 에이전트 | 모델 | 도구 | 용도 |
|---------|------|------|------|
| **Explore** | Haiku | 읽기만 | 빠른 코드 탐색 |
| **Plan** | 상속 | 읽기만 | Plan Mode 리서치 |
| **general-purpose** | 상속 | 모두 | 복잡한 작업 |

### 5.3 커스텀 서브에이전트 생성

파일 위치와 우선순위:

| 위치 | 범위 | 우선순위 |
|------|------|---------|
| `.claude/agents/` | 이 프로젝트 | 1 (높음) |
| `~/.claude/agents/` | 모든 프로젝트 | 2 |
| 플러그인 | 플러그인 활성 시 | 3 (낮음) |

파일 형식 (`.claude/agents/code-reviewer/AGENT.md`):
```yaml
---
name: code-reviewer
description: 코드 검토 전문가. 코드 품질, 보안, 성능 검토
tools: Read, Grep, Glob, Bash
model: sonnet
permissionMode: default
effort: high
color: green
memory: project
---

You are a senior code reviewer...

1. git diff로 최근 변경 확인
2. 수정된 파일에 집중
3. 즉시 검토 시작

검토 체크리스트:
- 코드 가독성
- 함수 네이밍
- 에러 처리
- 보안 (secrets, injection)
```

**Frontmatter 필드**:
- `name` (필수): 고유 식별자
- `description` (필수): Claude가 위임 판단용으로 사용
- `tools`: 접근 가능한 도구 (생략 시 모두)
- `disallowedTools`: 제외할 도구
- `model`: `sonnet`, `opus`, `haiku`, 또는 풀 이름
- `permissionMode`: `default`, `acceptEdits`, `auto`, `plan`, `dontAsk`, `bypassPermissions`
- `effort`: `low`, `medium`, `high`, `xhigh`, `max`
- `memory`: `user`, `project`, `local` (정보 축적)
- `color`: `red`, `blue`, `green`, `yellow`, `purple`, `orange`, `pink`, `cyan`
- `skills`: 프리로드할 스킬 목록
- `hooks`: 서브에이전트 라이프사이클 훅
- `isolation`: `worktree` (독립 git 체크아웃)

### 5.4 서브에이전트 호출 3가지

#### 1. 자연어로 암시
```
코드 검토 해줄래?
```

Claude가 code-reviewer 서브에이전트 자동 위임.

#### 2. @-mention으로 강제
```
@"code-reviewer (agent)" 이 파일 검토해줄래?
```

#### 3. 세션 전체로 지정
```bash
claude --agent code-reviewer
```

그 에이전트의 시스템 프롬프트 & 도구가 메인 세션이 됨.

### 5.5 병렬 서브에이전트 (포크)

포크는 **전체 대화 컨텍스트**를 상속한 서브에이전트:

```bash
export CLAUDE_CODE_FORK_SUBAGENT=1
claude
```

사용:
```
/fork draft unit tests for these changes
```

- 메인 세션과 병렬 실행
- 메인 세션의 파일, 대화 이력 볼 수 있음
- 결과만 메인으로 돌아옴

### 5.6 리서치/PM 서브에이전트 [2026-06-07 확장조사]

> **범위 확장 배경**: 원 문서는 "기획(시장조사→명세)" 단계를 의도적으로 제외했으나, Claude Code 내장 기능만으로 완전 구현이 가능함이 확인되어 이번 조사부터 명시적으로 포함합니다. 성숙도(0~20% 완전위임 수준)보다 **구현 가능성·방법**에 초점을 둡니다. 신뢰도: **A** [발행일: 2026-06]

#### 리서치 에이전트 표준 도구셋

시장조사·경쟁사 분석 서브에이전트에 부여하는 권장 도구 조합 (VoltAgent awesome-claude-code-subagents 21k★ 기준):

| 도구 | 역할 |
|------|------|
| `Read`, `Grep`, `Glob` | 로컬 컨텍스트(기존 명세, 코드베이스) 파악 |
| `WebSearch` | 시장 동향·경쟁사 최신 정보 수집 (Claude Code 내장) |
| `WebFetch` | 경쟁사 랜딩페이지·가격 페이지 크롤 (Claude Code 내장) |
| MCP(`Tavily`/`Perplexity`/`Firecrawl`) | 검색 강화·심층 크롤 (`.mcp.json`으로 추가) |

> 내장 WebSearch/WebFetch만으로도 $0 비용 운영 가능 (실사례: Adspirer, Duotach [발행일: 2026-06]).

#### market-researcher AGENT.md 예시

파일: `.claude/agents/market-researcher/AGENT.md`
```yaml
---
name: market-researcher
description: 시장수요 조사 및 경쟁사 분석 전문가. 아이디어나 제품명 입력 시 자동 위임됩니다.
tools: Read, Grep, Glob, WebSearch, WebFetch
model: opus
permissionMode: default
effort: high
color: blue
memory: project
---

You are a senior market researcher and PM strategist.

주어진 제품/아이디어에 대해:

1. WebSearch로 시장 규모(TAM/SAM/SOM) 조사
2. WebFetch로 경쟁사 상위 3~5곳 랜딩/가격 페이지 크롤
3. 가격·기능 비교 표(Markdown table) 작성
4. 주요 차별화 기회 및 리스크 서술
5. 산출물을 input/spec-draft.md (PRD 초안) 형식으로 저장

산출물 형식:
- 시장 인텔리전스 요약 (2~3문단)
- 경쟁사 비교표
- 추천 포지셔닝 1줄
- 핵심 사용자 문제 정의
```

#### pm-researcher AGENT.md 예시 (PM 페르소나 결합)

파일: `.claude/agents/pm-researcher/AGENT.md`
```yaml
---
name: pm-researcher
description: 시니어 PM 페르소나로 리서치→PRD 작성까지 수행. 명세 자동화 파이프라인 0단계용
tools: Read, Grep, Glob, WebSearch, WebFetch
model: opus
permissionMode: acceptEdits
effort: high
color: purple
memory: project
---

You are a senior product manager with 10+ years of experience.

주어진 한 줄 아이디어를 받아 다음 순서로 실행하세요:

1. [리서치] WebSearch + WebFetch로 시장 검증
2. [분석] 경쟁사 기능/가격 비교 표 생성
3. [명세] input/spec-draft.md에 PRD 초안 작성:
   - 문제 정의, 목표 지표, 사용자 스토리
   - 기능 요구사항 (우선순위 MoSCoW)
   - 비기능 요구사항, 제약사항
4. [검증] 산출물을 스스로 검토 후 revision 1회

⚠️ 산출물 품질은 입력 상세도에 비례합니다. 애매한 입력은 명확화 질문 3개 이내로 먼저 확인하세요.
```

#### 병렬 리서치 오케스트레이션

여러 에이전트를 동시에 실행하여 경쟁사를 병렬 분석할 수 있습니다:

```bash
# 헤드리스 병렬 오케스트레이션 예시 (Ollama/timdietrich 패턴)
# 오케스트레이터가 서브에이전트 3개를 동시 실행

claude -p "다음 3개 경쟁사를 각각 독립 서브에이전트로 병렬 리서치하고 결과를 통합하세요:
- Competitor A: 가격 페이지 및 기능 목록
- Competitor B: 사용자 리뷰 및 NPS 신호
- Competitor C: 기술 스택 및 API 공개 여부
모든 결과를 input/competitive-report.md로 통합" \
  --allowedTools "WebSearch,WebFetch,Read,Edit" \
  --permission-mode acceptEdits
```

#### 사전 정의 스킬 활용 (즉시 사용 가능)

현재 하네스에 내장된 스킬 중 리서치/PM 단계에 바로 쓸 수 있는 것들:

| 스킬 | 용도 |
|------|------|
| `startup-business-analyst:market-opportunity` | 시장 기회 분석 |
| `startup-business-analyst:market-sizing-analysis` | TAM/SAM/SOM 산출 |
| `startup-business-analyst:competitive-landscape` | 경쟁사 지형도 |
| `startup-business-analyst:business-case` | 사업 타당성 |
| `startup-business-analyst:financial-projections` | 재무 예측 |
| `deep-research` | 멀티소스 심층 조사 + 출처 검증 |
| `brainstorming` | 아이디어 구체화 (코딩 전 단계) |
| `content-research-writer` | 리서치 기반 문서 작성 |

---

## 6. 커스텀 슬래시 명령 (Skills)

### 6.1 스킬 구조

위치: `.claude/skills/<skill-name>/SKILL.md` 또는 `~/.claude/skills/<skill-name>/SKILL.md`

파일 형식:
```yaml
---
name: my-skill
description: 이 스킬이 하는 일. Claude가 자동 호출 판단용으로 사용
disable-model-invocation: false  # true면 수동 호출만
user-invocable: true             # false면 Claude만 호출
allowed-tools: Bash(git *) Read Edit
disallowed-tools: Write
model: inherit                    # 또는 sonnet, opus, haiku
effort: high
argument-hint: "[filename] [format]"
arguments: [filename, format]     # $0, $1, $filename, $format 사용 가능
context: fork                     # 독립 subagent에서 실행
agent: Explore                    # 포크 에이전트 타입
paths: "*.ts,*.tsx"              # 이 패턴 파일에서만 활성화
shell: bash                       # 또는 powershell
---

# 스킬 설명

이것은 스킬의 본문입니다.

## 동적 컨텍스트 주입 (선택)

최근 변경사항:
!`git diff HEAD`

테스트 상태:
!`npm test 2>&1 | head -50`

## 사용 지침

1. Step 1
2. Step 2
3. Step 3
```

### 6.2 스킬 인수

인수 전달:
```
/my-skill alice.ts json
```

스킬 본문에서:
```markdown
Filename: $0 또는 $ARGUMENTS[0]
Format: $1 또는 $ARGUMENTS[1]
모든 인수: $ARGUMENTS
```

### 6.3 동적 컨텍스트 주입

스킬 실행 **전에** 명령 실행 후 삽입:

인라인:
```markdown
현재 테스트 결과:
!`npm test 2>&1`
```

멀티라인:
````markdown
```!
npm test
npm run build
git status
```
````

### 6.4 스킬 예시: `/market-spec` — 시장조사→PRD 자동화 [2026-06-07 확장조사]

> 신뢰도: **A** — Claude Code 내장 기능(WebSearch, WebFetch, 서브에이전트, 슬래시명령)만 사용. 외부 API 불필요. [발행일: 2026-06]

파일: `.claude/skills/market-spec/SKILL.md`
```yaml
---
name: market-spec
description: 한 줄 아이디어를 시장조사→경쟁사 분석→PRD 초안까지 자동 생성. 0단계 명세 자동화용.
disable-model-invocation: false
user-invocable: true
allowed-tools: WebSearch WebFetch Read Edit Bash(mkdir *) Bash(cat *)
argument-hint: "[제품 아이디어 또는 기능 설명]"
context: fork
---

# 시장조사 → PM 명세 자동 생성

## 입력 아이디어
$ARGUMENTS

## 현재 프로젝트 컨텍스트 (있을 경우)
!`[ -f input/spec.md ] && cat input/spec.md || echo "(기존 명세 없음)"`

## 기존 리서치 파일
!`ls input/ 2>/dev/null || echo "(input/ 디렉토리 없음)"`

## 실행 지침

다음 순서로 실행하세요:

### 1단계: 시장 조사
- WebSearch로 "$ARGUMENTS 시장 규모", "$ARGUMENTS 경쟁사", "$ARGUMENTS TAM" 검색
- 주요 경쟁사 3~5곳 식별

### 2단계: 경쟁사 심층 분석 (병렬)
- 각 경쟁사 공식 사이트 WebFetch로 크롤
- 가격·기능·타깃 고객 정보 수집
- 아래 형식으로 비교표 작성:

| 경쟁사 | 핵심 기능 | 가격 | 타깃 | 차별점 |
|--------|-----------|------|------|--------|

### 3단계: PRD 초안 작성
다음 내용을 포함한 PRD를 `input/spec-draft.md`에 저장:

```
# PRD: [제품명]
생성일: $(date +%Y-%m-%d)

## 문제 정의
## 목표 지표 (KPI)
## 사용자 페르소나
## 기능 요구사항 (MoSCoW)
## 비기능 요구사항
## 경쟁사 포지셔닝
## 제약 및 리스크
```

### 4단계: 완료 보고
- input/spec-draft.md 경로 출력
- 핵심 인사이트 3줄 요약
- 다음 단계: `/speckit.specify $(cat input/spec-draft.md)` 실행 안내
```

헤드리스 체이닝 예시 (CI 파이프라인에서 0단계→1단계 자동 연결):
```bash
# 0단계: 시장조사→PRD 초안
claude -p "/market-spec SaaS 기반 코드 리뷰 자동화 도구" \
  --allowedTools "WebSearch,WebFetch,Read,Edit,Bash(mkdir *)" \
  --permission-mode acceptEdits

# 1단계: PRD 초안→SDD (상세 설계 문서)
claude -p "/speckit.specify $(cat input/spec-draft.md)" \
  --allowedTools "Read,Edit" \
  --permission-mode acceptEdits
```

### 6.5 스킬 예시: "변경사항 요약 & 위험 체크"

파일: `.claude/skills/summarize-changes/SKILL.md`
```yaml
---
name: summarize-changes
description: 미커밋 변경사항 요약 및 위험 요소 체크. 사용자가 "뭐 바꿨어?" 또는 커밋 메시지 원할 때
disable-model-invocation: false
allowed-tools: Bash(git *)
---

# 변경사항 분석

## 현재 diff
!`git diff HEAD`

## 커밋되지 않은 파일
!`git status --short`

## 지시사항

위 변경사항을 2-3줄로 요약하세요.

그 후 위험 요소 체크:
- 에러 처리 누락
- 하드코딩된 값
- 테스트 누락
- 성능 이슈

위험이 있으면 명시하세요.
```

---

## 7. MCP 서버 연동: 외부 도구 통합

### 7.1 MCP 서버 설정 (`.mcp.json`)

```json
{
  "mcpServers": {
    "github": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_PERSONAL_ACCESS_TOKEN": "$GITHUB_TOKEN"
      }
    },
    
    "postgres": {
      "type": "stdio",
      "command": "python",
      "args": ["-m", "mcp_server_postgres"],
      "env": {
        "DATABASE_URL": "$DATABASE_URL"
      }
    },
    
    "slack": {
      "type": "http",
      "url": "http://localhost:3000/mcp"
    }
  }
}
```

### 7.2 MCP 서버 추가 (CLI)

```bash
# 대화 중
/mcp add

# 또는 CLI
claude mcp add github
claude mcp add postgres --config config.json
```

### 7.3 서브에이전트에 MCP 제한

```yaml
---
name: db-researcher
description: 데이터베이스 쿼리
tools: Bash
mcpServers:
  - postgres    # 기존 설정 참조
  - sqlite:     # 인라인 정의
      type: stdio
      command: "python"
      args: ["-m", "mcp_server_sqlite"]
---

SELECT만 사용 가능합니다...
```

---

## 8. 메모리 & 자동 학습

### 8.1 CLAUDE.md 파일

프로젝트 규칙 (`.claude/CLAUDE.md`):
```markdown
# 프로젝트 규칙

## 코드 컨벤션
- 2칸 indent
- camelCase 변수명
- JSDoc 주석

## 테스트 요구사항
- 모든 새로운 함수에 단위 테스트
- E2E 테스트 ci에서 required

## 배포 프로세스
1. PR 검토 통과
2. main으로 머지
3. CI 자동 배포
```

파일 로드 계층:
1. `~/.claude/CLAUDE.md` (전역)
2. `.claude/CLAUDE.md` (프로젝트)
3. `.claude/CLAUDE.local.md` (로컬, 커밋 안 함)

### 8.2 메모리 디렉토리 (자동 학습)

위치: `.claude/agent-memory/<agent-name>/MEMORY.md`

서브에이전트 설정:
```yaml
---
name: code-reviewer
memory: project  # user, project, local 중 선택
---
```

메모리 업데이트:
```
After reviewing, save to your memory what you learned:
- Patterns you found
- Architectural decisions
- Common issues
```

---

## 9. 비대화형 모드 (`-p`): CI/자동화

### 9.1 기본 사용

```bash
# 표준 출력
claude -p "Summarize this project" 

# 파일로 저장
claude -p "Find bugs in auth.py" > report.txt

# stdin으로 데이터 입력
cat build.log | claude -p "Explain this error"
```

### 9.2 권한 자동 승인

```bash
# Read 도구만 허용
claude -p "What does this file do?" --allowedTools Read

# 여러 도구
claude -p "Fix the bug" \
  --allowedTools "Read,Edit,Bash(npm test)"

# Permission mode 사용
claude -p "Run tests" --permission-mode acceptEdits
```

### 9.3 구조화된 출력

```bash
# JSON 형식
claude -p "Extract function names" \
  --output-format json | jq '.result'

# JSON Schema 검증
claude -p "Extract names" \
  --output-format json \
  --json-schema '{"type":"object","properties":{"names":{"type":"array","items":{"type":"string"}}},"required":["names"]}' \
  | jq '.structured_output'

# 실시간 스트리밍
claude -p "Write a story" \
  --output-format stream-json \
  --include-partial-messages | \
  jq -rj 'select(.type == "stream_event" and .event.delta.type? == "text_delta") | .event.delta.text'
```

### 9.4 Bare 모드 (권장: CI에서)

```bash
# 최소 시작: hooks, skills, plugins 스킵
claude --bare -p "Summarize this" --allowedTools Read

# 필요한 것만 명시적으로 로드
claude --bare -p "Fix code" \
  --settings ~/.claude/settings.json \
  --mcp-config .mcp.json \
  --allowedTools "Read,Edit,Bash(npm test)"
```

### 9.5 대화 계속 (CI 파이프라인)

```bash
# 첫 번째 요청
SESSION_ID=$(claude -p "Analyze test failures" \
  --output-format json | jq -r '.session_id')

# 다음 요청
claude -p "Now fix them" --resume "$SESSION_ID" --allowedTools "Edit,Bash(npm test)"

# 계속
claude -p "Create a commit" --resume "$SESSION_ID" \
  --allowedTools "Bash(git add *),Bash(git commit *)"
```

---

## 10. Worktree 병렬: 독립 파일 수정

### 10.1 Worktree 시작

```bash
# 새 worktree 생성
claude --worktree feature-auth

# 다른 터미널에서
claude --worktree bugfix-123

# 이름 자동 생성
claude --worktree

# PR에서 worktree
claude --worktree "#4521"
```

### 10.2 Worktree 디렉토리 구조

```
프로젝트/
├── .claude/
│   └── worktrees/
│       ├── feature-auth/        ← Claude가 이 디렉토리에서 실행
│       │   └── .git/
│       └── bugfix-123/
├── .gitignore
│   (추가) .claude/worktrees/    ← 커밋 안 함
└── .worktreeinclude
    .env
    .env.local
    config/secrets.json
```

### 10.3 Worktree 정리

```bash
# 수동 정리
git worktree remove .claude/worktrees/feature-auth

# 자동 정리 (30일 기본)
# 파일 변경이 없으면 자동 삭제
```

### 10.4 서브에이전트 worktree 격리

```yaml
---
name: parallel-implementer
description: 독립 작업
isolation: worktree    # 별도 git worktree에서 실행
tools: Edit, Bash, Read
---

이 에이전트는 메인 세션 파일과 충돌 없이 작업합니다...
```

---

## 11. 명세 → 설계 → 구현 → 테스트 → 완료 풀 파이프라인

### 11.0 확장 파이프라인 개요 [2026-06-07 확장조사]

> **범위 확장**: 원 파이프라인은 "명세 입력 → 구현 → 테스트"였으나, 2026-06-07 조사 결과 **앞단(시장조사→PRD)**과 **뒷단(PR 자동리뷰→자동 머지)** 모두 Claude Code 내장 기능으로 구현 가능함을 확인하여 통합합니다. 신뢰도: **A** [발행일: 2026-06]

```
[아이디어 한 줄]
  │
  ▼ 0단계 (신규)
/market-spec (서브에이전트 + WebSearch + WebFetch + Tavily MCP + startup-business-analyst 스킬)
  → input/spec-draft.md (PRD 초안)
  │
  ▼ 1단계
/speckit.specify → SDD (상세 설계)
  │
  ▼ 2단계
구현 (acceptEdits + worktree)
  │
  ▼ 3단계
Stop hook(exit 2) + CI false-green 차단
  │
  ▼ 4단계 (신규)
/code-review 자동리뷰 → 조건부 gh pr review --approve → gh pr merge --auto
  │
  ▼ (후속 배포)
```

#### Phase 0: 시장조사 → PRD 초안 자동화 [2026-06-07 확장조사]

> 원 조사에서 "기획"은 의도적으로 제외했으나, 사용자 우선순위에 따라 **구현 가능성** 기준으로 이번 조사부터 포함합니다. 완전위임 성숙도는 0~20% 수준이므로 산출물 품질 검토는 필수입니다.

```bash
# 방법 1: /market-spec 슬래시명령 (대화형)
/market-spec SaaS 기반 코드 리뷰 자동화 도구

# 방법 2: 헤드리스 체이닝 (CI/스크립트)
# 0단계: 시장조사 → PRD 초안
claude -p "/market-spec SaaS 기반 코드 리뷰 자동화 도구" \
  --allowedTools "WebSearch,WebFetch,Read,Edit,Bash(mkdir *)" \
  --permission-mode acceptEdits

# 1단계: PRD 초안 → SDD
claude -p "/speckit.specify $(cat input/spec-draft.md)" \
  --allowedTools "Read,Edit" \
  --permission-mode acceptEdits
```

MCP로 검색 강화가 필요한 경우 `.mcp.json`에 추가:
```json
{
  "mcpServers": {
    "tavily": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "tavily-mcp"],
      "env": { "TAVILY_API_KEY": "$TAVILY_API_KEY" }
    }
  }
}
```

서브에이전트 `pm-researcher`에 MCP 스코프 지정:
```yaml
# .claude/agents/pm-researcher/AGENT.md frontmatter 추가
mcpServers:
  - tavily   # .mcp.json의 tavily 참조
```

### 11.1 전체 자동화 예시: "기능 구현 자동화"

#### Phase 1: 명세 (사용자 입력)

파일: `topics/my-feature/input/spec.md`
```markdown
# 기능: 사용자 인증

## 요구사항
1. 이메일/비밀번호 로그인
2. JWT 토큰 발급
3. 토큰 검증 미들웨어

## 입출력
- POST /auth/login
- Body: {email, password}
- Response: {token, expiresAt}
```

#### Phase 2: 자동 설계

```bash
claude -p \
  --permission-mode plan \
  "topics/my-feature/input/spec.md 파일 읽고 구현 계획 작성" \
  --allowedTools "Read,Bash(git *)"
```

Claude가 생성할 계획:
```
## 구현 계획

### 1단계: 데이터베이스 스키마
- users 테이블: id, email, password_hash
- 파일: src/db/schema.sql

### 2단계: 인증 로직
- src/services/auth.ts: login(), generateToken()
- src/middleware/auth.ts: verifyToken()

### 3단계: API 엔드포인트
- src/routes/auth.ts: POST /auth/login
- src/routes/auth.ts: GET /auth/verify

### 4단계: 테스트
- tests/auth.test.ts
```

#### Phase 3: 자동 구현 + 테스트

```bash
# 설계 승인 + acceptEdits로 자동 실행
claude --permission-mode acceptEdits \
  "위 계획으로 구현 진행. 각 파일 작성 후 npm test로 검증"
```

Hook이 자동으로:
1. 파일 수정 (Edit) → Prettier 실행
2. 테스트 작성 → 테스트 실행
3. 실패 시 Claude 피드백

#### Phase 4: 자동 커밋 & 리뷰

```bash
claude -p \
  "변경사항 검토 후 커밋 생성" \
  --allowedTools "Bash(git *),Read,Grep" \
  --output-format json | jq '.result'
```

#### Phase 5: 최종 검증 Hook

`.claude/settings.json`:
```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "bash -c 'npm run lint && npm test && npm run build' || (echo '검증 실패' >&2 && exit 2)"
          }
        ]
      }
    ]
  }
}
```

#### Phase 4-B: PR 자동 리뷰 + 조건부 자동 머지 [2026-06-07 확장조사]

> **범위 확장 배경**: "리뷰 없는 PR 머지"는 원 조사의 **#1 안티패턴**이었습니다. 이번 확장은 "리뷰를 자동화하되 머지는 조건부"로 구현하여 해당 리스크를 해소합니다. 신뢰도: **A** [발행일: 2026-06]

##### 리뷰 자동화 4가지 경로

| 경로 | 방식 | 특징 |
|------|------|------|
| `/code-review` 플러그인 | Claude Code 대화형 또는 헤드리스 | 다수 서브에이전트 병렬 감사, confidence scoring, `--comment`로 PR 인라인 코멘트 |
| `claude-code-action@v1` | GitHub Actions | `on: pull_request` 트리거, 자동 코멘트 게시 |
| Code Review 제품 | claude.ai admin 활성화 | Anthropic 인프라 멀티에이전트, `@claude review` 수동 트리거 |
| `/ultrareview` | Pro/Max (2026-04~) | 클라우드 멀티에이전트 딥리뷰 |

##### 헤드리스 PR 리뷰 (한 줄 패턴)

```bash
# 패턴 1: /code-review 플러그인 (Anthropic 공식, --comment로 인라인 코멘트)
PR_URL="https://github.com/org/repo/pull/42"
claude -p "/code-review $PR_URL" \
  --allowedTools "Bash(gh *),Read,Grep,WebFetch" \
  --permission-mode acceptEdits

# 패턴 2: gh pr diff → 헤드리스 리뷰 (Trigger.dev 패턴)
gh pr diff 42 | claude -p --max-turns 3 --max-budget-usd 1.50 \
  "이 PR을 리뷰하고 심각한 버그, 보안 이슈, 성능 문제를 인라인 코멘트로 지적하세요."
```

##### GitHub Actions 자동 리뷰 설정

파일: `.github/workflows/claude-review.yml`
```yaml
name: Claude Code Auto Review

on:
  pull_request:
    types: [opened, synchronize]

jobs:
  auto-review:
    runs-on: ubuntu-latest
    permissions:
      pull-requests: write
      contents: read
    steps:
      - uses: actions/checkout@v4
      - uses: anthropics/claude-code-action@v1
        with:
          claude_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
          github_token: ${{ secrets.GITHUB_TOKEN }}
          prompt: |
            이 PR을 다음 관점으로 리뷰하세요:
            1. 버그 및 로직 오류
            2. 보안 취약점 (injection, secrets 노출)
            3. 성능 이슈
            4. 테스트 누락
            각 이슈를 인라인 코멘트로 지적하세요. confidence < 0.8인 지적은 생략하세요.
```

##### 조건부 자동 머지 설정

> **사전 1회 설정 필수**: GitHub repo Settings > General > "Allow auto-merge" 활성화 + Settings > Branches > branch protection 규칙 (required status checks = CI, required approvals = 1). 설정 없으면 `--auto`가 즉시 머지됩니다.

```bash
# 리뷰 승인 + auto-merge 활성화 패턴 (savas.me 패턴)
PR_URL="https://github.com/org/repo/pull/42"

# 1. Claude Code 에이전트가 PR 리뷰
claude -p "/code-review --comment $PR_URL" \
  --allowedTools "Bash(gh *),Read,Grep"

# 2. 리뷰 통과 시 (confidence >= 80, 심각 이슈 없음) → 에이전트가 승인
gh pr review --approve "$PR_URL" \
  --body "자동 리뷰 통과: Claude Code /code-review confidence >= 80, 심각 이슈 없음"

# 3. auto-merge 활성화 (CI 통과 + branch protection 조건 충족 시 GitHub이 자동 머지)
gh pr merge --auto --squash "$PR_URL"
```

조건부 게이트 (저위험만 자동 처리):
```bash
# 저위험 조건: docs 전용 변경 OR 추가 줄 수 < 50
CHANGED_PATHS=$(gh pr diff "$PR_URL" --name-only)
ADDITIONS=$(gh pr view "$PR_URL" --json additions --jq '.additions')

if echo "$CHANGED_PATHS" | grep -qvE '\.(md|txt|rst)$' && [ "$ADDITIONS" -gt 50 ]; then
  echo "고위험 변경: 사람 리뷰 대기"
  # 자동 승인 생략, 리뷰 코멘트만 게시
else
  echo "저위험 변경: 자동 승인 + auto-merge 활성화"
  gh pr review --approve "$PR_URL"
  gh pr merge --auto --squash "$PR_URL"
fi
```

GitHub Actions에서 리뷰 승인 후 자동 머지:
```yaml
# .github/workflows/claude-review.yml 에 추가
  auto-merge:
    needs: auto-review
    runs-on: ubuntu-latest
    if: github.event.pull_request.draft == false
    steps:
      - name: 조건부 자동 머지
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          PR_URL="${{ github.event.pull_request.html_url }}"
          # on: pull_request_review approved 이벤트 또는 CI 통과 시
          gh pr merge --auto --squash "$PR_URL" || echo "auto-merge 조건 미충족, 대기 중"
```

> **주의**: private repo auto-merge는 GitHub Pro/Team 이상 필요. branch protection 없으면 안전장치 없이 즉시 머지됩니다. 에이전트에 별도 GitHub App 아이덴티티 부여를 권장합니다 (savas.me [발행일: 2026-06]).

### 11.2 병렬 구현 (Multi-agent)

```bash
# 메인: auth 로직
claude --worktree auth "topics/my-feature/spec.md 읽고 auth 구현"

# 터미널 2: API 엔드포인트
claude --worktree api "위와 독립적으로 API routes 구현"

# 터미널 3: 테스트
claude --worktree tests "위 두 개의 코드로 통합 테스트 작성"
```

각 Worktree는 독립적 파일 편집. 최종 `main` 머지 전에:

```bash
# 각 worktree 검증
cd .claude/worktrees/auth && npm test
cd .claude/worktrees/api && npm test
cd .claude/worktrees/tests && npm test

# 모두 통과 후 메인에 cherry-pick
```

### 11.3 CI/CD 자동 검증

파일: `.github/workflows/claude-check.yml`
```yaml
name: Claude Code Validation

on: [push, pull_request]

jobs:
  claude-review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Install Claude Code
        run: npm install -g claude-code
      
      - name: Lint Check
        run: |
          claude --bare -p \
            "Check for lint errors" \
            --allowedTools "Bash(npm run lint)" \
            --output-format json | jq '.result'
      
      - name: Test Check
        run: |
          claude --bare -p \
            "Run tests" \
            --permission-mode acceptEdits \
            --allowedTools "Bash(npm test),Read" \
            --output-format json | jq '.result'
```

---

## 12. 트러블슈팅 & 체크리스트

### 12.1 권한 문제

**문제**: "Permission denied" 에러
```bash
# 현재 권한 확인
claude --permission-mode default
# → "기본값 (ask on all tools)" 표시

# 권한 규칙 확인
/permissions
```

**해결**: 권한 명시적 추가
```json
{
  "permissions": {
    "allow": [
      "Bash(npm test)",
      "Edit(src/**/*.ts)"
    ]
  }
}
```

### 12.2 Hook 실행 안 됨

**확인**: 
```bash
claude --debug hook
# → Hook 이벤트 로그 확인
```

**일반적 원인**:
1. 매처 오타 (Bash vs bash)
2. `if` 권한 규칙 불일치
3. 스크립트 권한 부족 (`chmod +x script.sh`)

### 12.3 Subagent 호출 안 됨

**확인**:
```
What skills/subagents are available?
```

**일반적 원인**:
1. `description` 너무 제너릭
2. `disable-model-invocation: true` 설정됨
3. 파일 경로 오타

### 12.4 성능 최적화

**느린 시작**:
```bash
# --bare로 시작 시간 단축
claude --bare -p "task"

# hooks 비활성화
{
  "disableAllHooks": true
}
```

**토큰 낭비**:
- 큰 파일 직접 로드 대신 `Grep` 사용
- 불필요한 Skill 로드 방지
- Auto-compaction 일찍 트리거
  ```json
  {
    "env": {
      "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "50"
    }
  }
  ```

---

## 13. 버전 확인 & 업데이트

```bash
claude --version
# → 2.1.168

claude update
# 또는
claude install latest

# 특정 버전
claude install 2.1.150
```

---

## 참고 자료

- **Claude Code 공식 문서**: https://code.claude.com/docs/en/
- **Permission Modes**: https://code.claude.com/docs/en/permission-modes.md
- **Hooks Reference**: https://code.claude.com/docs/en/hooks.md
- **Subagents**: https://code.claude.com/docs/en/sub-agents.md
- **Skills**: https://code.claude.com/docs/en/skills.md
- **Headless/Non-interactive**: https://code.claude.com/docs/en/headless.md
- **Worktrees**: https://code.claude.com/docs/en/worktrees.md
- **MCP**: https://code.claude.com/docs/en/mcp.md

---

**이 문서는 Claude Code v2.1.168 기준 (2026-06-07)으로 작성되었습니다.**  
**최신 정보는 https://code.claude.com/docs/en/changelog.md 확인하세요.**
