<!--
SYNC IMPACT REPORT
==================
Version change: v2.0.0 → v2.0.0 (no bump)
Bump rationale: Re-validation pass on 2026-06-07. User input "코드품질·테스트우선·보안·성능 원칙"
               maps exactly to the four existing principles. All content already conforms;
               no semantic changes warranted.

Principles verified (unchanged):
  §1 Code-Quality  — 6 sub-rules (Library-First, YAGNI, Explicit-Contracts,
                     No-Silent-Errors, Observability, Complexity-Tracking)
  §2 Test-First    — 4 sub-rules (Red-Green, Integration-Priority, EARS, False-Green-Forbidden)
  §3 Security      — 5 sub-rules (No-Secrets, Input-Validation, Least-Privilege,
                     Dangerous-Command-Blocking, Security-Logging)
  §4 Performance   — 4 sub-rules (Define-Goals-First, Measure-Before-Optimizing,
                     Regression-Gate, Efficiency-Conscious-Design)

Templates validated (no updates required):
  ✅ .specify/templates/plan-template.md — Constitution Check gate §1–§4 present;
     Complexity Tracking table (§1.6 justified exceptions) present.
  ✅ .specify/templates/spec-template.md — FR-005 security logging (→§3.5);
     SC-002 performance metric (→§4.1); EARS acceptance scenarios (→§2.3).
  ✅ .specify/templates/tasks-template.md — Test tasks with fail-first note (→§2.1);
     security hardening task (→§3); performance optimization task (→§4.2);
     Phase N polish structure (→§1–§4).

Deferred TODOs: none.
-->

# 프로젝트 헌법 (Constitution)

**Version**: v2.0.0
**Ratification Date**: 2026-06-07
**Last Amended**: 2026-06-07
**Amendment Procedure**: See §Governance

본 헌법은 모든 명세·계획·구현·검증 단계에서 준수해야 하는 **핵심 원칙(4원칙)**을 정의합니다.
각 원칙은 협상 불가의 기준선이며, 예외는 반드시 정당화 기록과 함께 명시되어야 합니다.

---

## 1. Code-Quality (코드품질)

**MUST** follow these sub-rules as a non-negotiable baseline:

1.1 **Library-First**: 모든 기능은 독립적·재사용 가능한 모듈로 먼저 설계한다.
검증된 외부 라이브러리를 우선 채택하고 바퀴를 재발명하지 않는다.

1.2 **Simplicity (YAGNI)**: 지금 필요하지 않은 추상화·일반화·옵션을 추가하지 않는다.
가장 단순하게 동작하는 설계를 우선하고, 복잡도는 입증된 필요가 있을 때만 도입한다.

1.3 **Explicit-Contracts**: 모든 모듈·서비스·API의 입력/출력/오류/불변식을 명시적 계약으로
문서화한다. 계약 변경은 코드보다 먼저 합의되고 가시적으로 추적된다.

1.4 **No-Silent-Errors**: 에러를 조용히 삼키지 않는다. 빈 catch로 예외를 묵살하거나
실패를 성공으로 위장하는 코드를 금지한다. 모든 실패는 로깅되거나 호출자에게 전파된다.

1.5 **Observability**: 구조화된 로깅·핵심 지표·진단 가능한 오류 메시지를 제공하여
장애 시 원인 추적과 거짓완료 탐지가 가능하도록 한다.

1.6 **Complexity-Tracking**: 위 원칙에 대한 모든 예외는 정당화 사유와 함께 기록한다.
정당화되지 않은 복잡도는 제거 대상으로 간주한다.

**Rationale**: 코드품질은 유지보수 비용, 버그 밀도, 온보딩 속도에 직결된다.
라이브러리 우선·단순성·명시적 계약이 묶여야 실질적 품질 기준선이 된다.

---

## 2. Test-First (테스트우선)

**MUST** write tests before implementation code.

2.1 **Red-Green Discipline**: 테스트가 먼저 실패(red)한 뒤 구현으로 통과(green)시키는 순서를
반드시 지킨다. green 없이 다음 단계로 진행하지 않는다.

2.2 **Integration & Contract Tests Priority**: 통합 테스트와 계약(contract) 테스트를
단위 테스트보다 우선한다. 단위 테스트는 복잡한 순수 로직에 한정 사용한다.

2.3 **Testable Requirements (EARS)**: 요구사항은 테스트 가능한 형태
("When X / While Y / If Z … the system MUST …")로 표현한다.

2.4 **False-Green-Forbidden**: 테스트 삭제, 어서션 약화, `sys.exit(0)`·하니스 탈출 등으로
검증을 우회해 '통과'를 위장하지 않는다. typecheck/lint/test가 통과하지 않으면
'완료'를 선언할 수 없으며(Stop 훅이 `exit 2`로 차단한다).

**Rationale**: 테스트를 나중에 작성하면 구현 편향이 발생한다. 계약·통합 테스트 우선은
mock/prod 불일치로 인한 운영 장애를 사전에 차단한다.

---

## 3. Security (보안)

**MUST** treat security as the default, not an add-on.

3.1 **No Hardcoded Secrets**: 비밀키·토큰·패스워드는 하드코딩하지 않고 환경변수(`${ENV}`)로
참조한다. 비밀이 코드·로그·에러 메시지에 노출되지 않아야 한다.

3.2 **Input Validation**: 모든 외부 입력(사용자·API·파일)은 시스템 경계에서 검증한다.
신뢰 경계 안쪽 코드에는 추가 검증을 요구하지 않는다.

3.3 **Least Privilege**: 컴포넌트·프로세스·서비스 계정은 필요한 최소 권한만 갖는다.

3.4 **Dangerous-Command Blocking**: 위험 명령(`rm -rf /`, 대규모 삭제, 비가역 조작 등)은
PreToolUse 훅이 사전 차단한다. 우회를 시도하지 않는다.

3.5 **Security Logging**: 인증·권한 변경·보안 이벤트는 모두 로깅되어야 한다.

**Rationale**: 보안 결함은 사후 수정 비용이 기하급수적으로 증가한다.
기본값을 안전하게 설정해야 실수에 의한 취약점을 최소화할 수 있다.

---

## 4. Performance (성능)

**MUST** define and meet measurable performance goals before declaring a feature complete.

4.1 **Define Goals First**: 성능 목표(p95 응답시간, 처리량, 메모리 한도 등)는 구현 시작 전
명세(spec.md Success Criteria)에 정량적으로 기재한다. 목표가 없으면 성능 완료를
선언할 수 없다.

4.2 **Measure Before Optimizing**: 최적화는 프로파일링·측정 근거 없이 선행하지 않는다.
추측 기반 최적화(premature optimization)는 금지한다.

4.3 **Regression Gate**: 성능 회귀는 CI에서 감지되어야 한다. 기존 성능 목표를 하향 조정하려면
명시적 정당화와 승인이 필요하다.

4.4 **Efficiency-Conscious Design**: 알고리즘 복잡도·I/O 패턴·메모리 할당은 설계 단계에서
검토한다. 나중에 고치기 어려운 구조적 성능 문제를 사전에 차단한다.

**Rationale**: 성능은 기능과 동등한 요구사항이다. 목표 없는 성능 작업은 무한 토끼굴이
되거나 완전히 무시된다. 정량 목표와 측정 규율이 함께 있어야 실질적 효과가 있다.

---

## Governance

**Versioning Policy (Semantic Versioning)**:

- MAJOR: 원칙 삭제·재정의 등 하위 호환 불가 변경
- MINOR: 새 원칙·하위 규칙 추가 또는 실질적 확장
- PATCH: 명확화·문구 수정·비의미적 개선

**Amendment Procedure**:

1. 변경 제안을 PR로 제출하고 `docs: amend constitution` 레이블을 붙인다.
2. 변경 유형에 따라 버전을 올린다(위 Versioning Policy 참조).
3. `LAST_AMENDED_DATE`를 ISO 8601 형식(YYYY-MM-DD)으로 갱신한다.
4. 영향받는 템플릿(`plan-template.md`, `spec-template.md`, `tasks-template.md`)을
   동시에 업데이트한다 — 헌법과 템플릿이 어긋난 상태로 머지하지 않는다.
5. PR은 code-reviewer 에이전트 자동 리뷰 + 사람 1인 승인 후 머지한다.

**Compliance Review**:

- SDD 흐름의 Constitution Check 게이트(plan-template.md §Constitution Check)에서
  각 원칙 §1–§4을 점검한다.
- 위반 예외는 plan-template.md의 Complexity Tracking 표에 사유와 함께 기록한다.
