# Implementation Plan: NoShowGuard — 소규모 헬스장·PT 노쇼 감소 웹앱

**Branch**: `001-pt-noshow-guard` | **Date**: 2026-06-07 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-pt-noshow-guard/spec.md`

## Summary

소규모 헬스장·PT 스튜디오의 노쇼율을 줄이기 위한 웹앱. 핵심 기능: 회원·횟수권 관리, 예약 캘린더, 노쇼 자동 차감, 카카오 알림톡·SMS 리마인드 자동 발송. FastAPI(백엔드) + Next.js(프론트엔드) + PostgreSQL + APScheduler 스택으로 구현.

## Technical Context

**Language/Version**: Python 3.11 (backend), TypeScript 5.x / Node.js 20 (frontend)

**Primary Dependencies**:

- Backend: FastAPI 0.111, SQLAlchemy 2.0 (async), asyncpg, python-jose, passlib, APScheduler 3.10, structlog, solapi (CoolSMS/SOLAPI SDK)
- Frontend: Next.js 14 (App Router), React 18, TypeScript, Tailwind CSS, shadcn/ui, @fullcalendar/react, SWR

**Storage**: PostgreSQL 16 (primary), APScheduler PostgreSQL jobstore

**Testing**:

- Backend: pytest, httpx (AsyncClient), pytest-asyncio, factory_boy
- Frontend: Vitest, React Testing Library, Playwright (E2E)

**Target Platform**: Linux server (Docker Compose), 웹 브라우저 (모바일 대응)

**Project Type**: Web service (REST API + Next.js SSR/SPA)

**Performance Goals**:

- SC-004: 노쇼 처리 후 횟수권 차감+이력 기록 ≤5초 (p95)
- SC-003: 리마인드 발송 성공률 ≥98% (SMS 폴백 포함)
- SC-002: 운영자 온보딩(회원 등록→첫 예약) ≤15분 (중앙값)
- API p95 응답시간 ≤200ms (CRUD 엔드포인트)

**Constraints**:

- 메모리: 백엔드 컨테이너 ≤512MB (APScheduler 포함)
- 알림톡 실패 시 SMS 폴백 최대 2회 재시도
- SOLAPI 키 미설정 시 graceful degrade (알림 스킵)

**Scale/Scope**: MVP — 단일 시설 (1~3인 운영자), ~수백 예약/월

## Constitution Check

_GATE: Must pass before Phase 0 research. Re-check after Phase 1 design._

### §1 Code-Quality

- **§1.1 Library-First** ✅: FastAPI, SQLAlchemy, APScheduler, SOLAPI SDK — 바퀴 재발명 없음
- **§1.2 YAGNI** ✅: 멀티지점·결제·기간권은 명시적으로 P2/비목표로 제외
- **§1.3 Explicit-Contracts** ✅: OpenAPI 자동 생성(FastAPI); contracts/ 디렉터리에 API/알림 계약 명세
- **§1.4 No-Silent-Errors** ✅: structlog 구조화 로깅; 외부 API 오류는 ReminderLog에 기록
- **§1.5 Observability** ✅: 노쇼 처리, 알림 발송, 인증 이벤트 모두 로깅 (FR-013)
- **§1.6 Complexity-Tracking** ✅: 예외 없음 (표준 구조)

### §2 Test-First

- **§2.1 Red-Green** ✅: 각 태스크에서 테스트 먼저 작성 후 구현
- **§2.2 Integration Priority** ✅: 핵심 흐름(노쇼 차감, 리마인드 발송) 통합 테스트 우선
- **§2.3 EARS** ✅: spec.md 모든 시나리오가 Given-When-Then 형태로 기술됨
- **§2.4 False-Green-Forbidden** ✅: Stop 훅이 typecheck/lint/test 통과 강제

### §3 Security

- **§3.1 No Secrets** ✅: 모든 키는 환경변수(`.env`); SOLAPI·DB 자격증명 하드코딩 금지
- **§3.2 Input Validation** ✅: Pydantic v2 스키마로 모든 API 입력 검증
- **§3.3 Least Privilege** ✅: DB 사용자는 DML만, 마이그레이션 사용자만 DDL
- **§3.4 Dangerous Commands** ✅: PreToolUse 훅 적용
- **§3.5 Security Logging** ✅: 인증·노쇼 처리·권한 변경 이벤트 구조화 로깅 (FR-013)

### §4 Performance

- **§4.1 Goals Defined** ✅: SC-003 (98% 리마인드), SC-004 (5초 이내 차감), API p95 ≤200ms 명세 포함
- **§4.2 Measure First** ✅: 최적화는 프로파일링 결과 후 적용
- **§4.3 Regression Gate** ✅: CI에 pytest-benchmark 포함 (p95 응답시간 회귀 감지)
- **§4.4 Efficient Design** ✅: 횟수권 차감은 SELECT FOR UPDATE로 동시성 안전 처리

**Gate Result**: ✅ PASS — 모든 헌법 원칙 적합. 위반 없음.

## Project Structure

### Documentation (this feature)

```text
specs/001-pt-noshow-guard/
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output (/speckit-plan command)
├── data-model.md        # Phase 1 output (/speckit-plan command)
├── quickstart.md        # Phase 1 output (/speckit-plan command)
├── contracts/           # Phase 1 output (/speckit-plan command)
│   ├── api.md           # REST API 계약
│   └── notification.md  # 알림 채널 계약
└── tasks.md             # Phase 2 output (/speckit-tasks command - NOT created by /speckit-plan)
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── core/            # config, database, auth, logging
│   ├── models/          # SQLAlchemy ORM models
│   ├── schemas/         # Pydantic request/response schemas
│   ├── api/
│   │   └── v1/
│   │       ├── auth.py
│   │       ├── members.py
│   │       ├── bookings.py
│   │       ├── session_passes.py
│   │       └── dashboard.py
│   ├── services/
│   │   ├── booking_service.py
│   │   ├── noshow_service.py
│   │   ├── reminder_service.py
│   │   └── notification_service.py
│   └── scheduler/       # APScheduler setup + reminder jobs
└── tests/
    ├── contract/        # API contract tests (httpx AsyncClient)
    ├── integration/     # Service + DB integration tests
    └── unit/            # Pure logic unit tests

frontend/
├── src/
│   ├── app/             # Next.js 14 App Router pages
│   │   ├── (auth)/      # Login
│   │   ├── dashboard/   # 대시보드
│   │   ├── members/     # 회원 관리
│   │   ├── bookings/    # 예약 캘린더
│   │   └── book/[token]/ # 회원 웹 예약 링크 (P2)
│   ├── components/      # UI 컴포넌트
│   └── lib/             # API client (fetch wrapper), types
└── tests/
    ├── e2e/             # Playwright
    └── unit/            # Vitest + React Testing Library

docker-compose.yml       # PostgreSQL + backend + frontend
.env.example             # 환경변수 템플릿
```

**Structure Decision**: Option 2(웹 애플리케이션) 채택. FastAPI 백엔드 + Next.js 프론트엔드 분리 구조. APScheduler는 백엔드 프로세스 내 실행(PostgreSQL jobstore). 멀티지점·Celery·Redis는 MVP 비목표.

## Complexity Tracking

> 위반 없음 — 모든 헌법 원칙 적합.
