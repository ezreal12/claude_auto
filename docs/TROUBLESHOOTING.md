# 트러블슈팅 / 알려진 이슈

헤드리스 자동화에서 실제로 부딪힌 문제와 해결책. 모든 항목은 `test-evidence/`의 실행 트레이스로 검증됨.

---

## 1. SDD 체인이 specify에서 멈추고 `spec.md`가 안 생긴다 (가장 중요)

**증상**: `sdd-headless.sh` 또는 `claude -p "/speckit-specify ..."` 실행 시, 브랜치만 만들어지고 `specs/<feature>/spec.md`·`.specify/feature.json`이 생성되지 않은 채 종료(RESULT/success, turns 적음).

**원인**: `.specify/extensions.yml`의 필수 `before_specify` 훅(`speckit.git.feature`)이 중첩 `Skill` 호출을 일으킨다. 헤드리스 모드에서는 중첩 스킬이 끝난 뒤 부모 명령(specify)이 남은 단계(spec.md 생성)로 **이어가지 못하고 턴을 종료**한다. 권한·턴 예산 문제가 아니다.

**해결**: `.specify/extensions.yml`의 모든 훅을 `enabled: false`, `settings.auto_execute_hooks: false`로 유지한다(이 저장소는 이미 그렇게 설정됨). speckit 사양상 "spec 디렉토리·파일은 항상 specify 명령이 만들고 훅이 만들지 않으므로" 훅 없이도 정상 동작한다. GitHub 보류 중이라 피처 브랜치/자동커밋 효용도 작다.

**증거**: `test-evidence/traces/specify-isolated.trace.txt`(실패) vs `specify-fixed.trace.txt`(해결 후 turns=9, spec.md 10KB 생성).

---

## 2. 헤드리스에서 speckit 단계가 조용히 실패한다 (권한)

**증상**: 단계가 에러 없이 끝났는데 산출물(디렉토리/파일)이 없다.

**원인**: speckit는 `mkdir`/`cp`(템플릿)/`git`을 Bash로 실행한다. `--permission-mode acceptEdits`는 **파일 편집만** 자동승인하고 Bash는 자동승인하지 않아, 헤드리스에서 Bash 호출이 조용히 거부된다.

**해결**: 헤드리스 SDD/구현은 `--dangerously-skip-permissions`로 실행한다. `sdd-headless.sh`는 이미 그렇게 한다. **위험명령은 skip 모드에서도 PreToolUse 보안훅(`scripts/security-check.sh`)이 그대로 차단**하므로 안전망은 유지된다(검증: `traces/sec-under-skip.trace.txt`에서 `dd if=` 차단 확인).

---

## 3. 단계가 "Reached max turns"로 중단된다 (턴 예산)

**증상**: 로그에 `Error: Reached max turns (N)`.

**원인**: speckit 스킬은 템플릿 읽기·스크립트 실행·다중 파일 쓰기로 턴을 많이 쓴다. 특히 작은 모델일수록 더 쓴다.

**해결**: `sdd-headless.sh`의 단계별 `--max-turns`는 25~40으로 설정돼 있다. 부족하면 상향. 한 단계가 턴 소진해도 체인은 `[warn]` 후 계속 진행하니, 끝나고 산출물 존재로 진위를 판정한다.

---

## 4. 검증 게이트가 backend/frontend 테스트를 안 돈다 (폴리레포)

**증상**: 하위 디렉토리 앱의 테스트가 깨졌는데 Stop 훅이 통과시킨다.

**원인(과거 결함, 수정됨)**: 초기 `end-of-turn-check.sh`는 루트 `package.json`만 검사했다.

**해결**: 현재 게이트는 `. backend frontend server client api web services/* apps/*`를 순회하며 Node(typecheck/lint/test)·Python(ruff/pytest)을 검사한다. 새 하위 프로젝트 구조를 쓰면 이 목록에 디렉토리를 추가.

---

## 5. 백엔드 테스트가 DB 연결로 실패한다

**증상**: pytest가 PostgreSQL 연결 오류로 실패 → 게이트 exit 2 → 구현 루프가 진척 없이 반복.

**해결**: 테스트 전에 DB를 띄운다. `docker compose up -d postgres`(컨테이너 `noshow-guard-db:5432`). 끝나면 `docker compose down`.

---

## 6. 모델이 풀 구현을 완주하지 못한다

**증상**: `/speckit-implement`가 코드는 쓰는데 `tasks.md` 체크박스를 갱신하지 않거나, 생성 코드가 lint를 다수 위반.

**원인**: 작은 모델(예: Haiku 4.5)은 58태스크 규모 풀스택 무인 구현에 역량이 부족하다(실측: wave2에서 파일은 늘었으나 태스크 원장 미갱신, lint 38건 위반 → 게이트가 정확히 exit 2 차단).

**해결**: 무인 구현은 **Sonnet 이상** 사용. SDD 체인(명세~태스크)까지는 Sonnet으로 충분. 자세한 실측은 `test-evidence/REPORT.md`.

---

## 7. 헤드리스 구현 에이전트가 내 미커밋 작업까지 커밋해버린다

**증상**: `git log`에 "implement Phase N" 커밋이 있는데, 내가 손댄 인프라 파일까지 한 커밋에 섞여 있다.

**원인**: `--dangerously-skip-permissions` 구현 에이전트는 스스로 `git add -A && git commit`을 실행할 수 있다(보안훅은 `git commit`을 막지 않는다).

**해결**: 헤드리스 구현을 돌리기 **전에** 자신의 작업을 먼저 커밋/정리하고, 끝난 뒤 `git log`/`git show`로 무엇이 커밋됐는지 확인한다.

---

## 진단 도구: 추적 로깅

원인을 추측하지 말고 모델의 실제 행동을 본다:
```bash
scripts/trace-run.sh <label> "<프롬프트>" --model sonnet --dangerously-skip-permissions --max-turns 40
```
→ `test-evidence/traces/<label>.jsonl`(stream-json 원본) + `.trace.txt`(thinking/text/tool_use+입력/tool_result 렌더). 헤드리스 디버깅은 항상 이걸로 시작한다.
