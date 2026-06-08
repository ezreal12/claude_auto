---
description: "Task list for NoShowGuard — 소규모 헬스장·PT 노쇼 감소 웹앱"
---

# Tasks: NoShowGuard — 소규모 헬스장·PT 노쇼 감소 웹앱

**Input**: Design documents from `/specs/001-pt-noshow-guard/`

**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, contracts/api.md ✅, contracts/notification.md ✅, quickstart.md ✅

**Tests**: Included — constitution §2 (Test-First) requires Red-Green discipline. Write tests FIRST, ensure they FAIL, then implement.

**Organization**: Tasks grouped by user story to enable independent implementation and testing.
Build order differs from spec numbering: US3 (members) → US4 (bookings) → US1 (noshow) → US2 (reminders) → US5 (web booking) → US6 (dashboard).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: Maps to user story in spec.md (US1=NoShow, US2=Reminders, US3=Members, US4=Bookings, US5=WebBooking, US6=Dashboard)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project directory structure, toolchain, Docker environment

- [x] T001 Create project structure (backend/, frontend/, docker-compose.yml, .env.example) per plan.md
- [x] T002 Initialize backend Python 3.11 project with requirements.txt (fastapi, sqlalchemy[asyncio], asyncpg, alembic, python-jose, passlib, apscheduler, structlog, solapi, pytest, httpx, pytest-asyncio, factory-boy) in backend/
- [x] T003 [P] Initialize frontend Next.js 14 App Router project with TypeScript, Tailwind CSS, shadcn/ui, @fullcalendar/react, SWR in frontend/
- [x] T004 [P] Configure Docker Compose for PostgreSQL 16 + backend + frontend services in docker-compose.yml
- [x] T005 [P] Configure backend linting/formatting (ruff + black) in backend/pyproject.toml
- [x] T006 [P] Configure frontend ESLint + Prettier in frontend/.eslintrc.json and frontend/.prettierrc

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure shared across ALL user stories. No story work begins until this phase is complete.

**⚠️ CRITICAL**: All user story phases depend on this phase.

- [x] T007 Configure Pydantic settings management and environment variable loading in backend/app/core/config.py
- [x] T008 Set up SQLAlchemy 2.0 async engine + session factory in backend/app/core/database.py
- [x] T009 Initialize Alembic migrations with async support in backend/alembic/ and backend/alembic.ini
- [x] T010 [P] Set up structlog structured logging in backend/app/core/logging.py
- [x] T011 Create FastAPI app factory with CORS middleware and global error handlers in backend/app/main.py
- [x] T012 [P] Create all SQLAlchemy ORM models (Facility, Staff, Member, SessionPass, Booking, NoShowLog, ReminderLog, CancellationLog) in backend/app/models/
- [x] T013 Write and apply Alembic migration for all entities with indexes from data-model.md in backend/alembic/versions/001_initial_schema.py
- [x] T014 Implement JWT auth (login endpoint, token validation middleware, bcrypt password hashing) in backend/app/core/auth.py and backend/app/api/v1/auth.py
- [x] T015 [P] Set up APScheduler 3.10 with PostgreSQL jobstore in backend/app/scheduler/scheduler.py
- [x] T016 [P] Build frontend Next.js App Router skeleton with auth-protected layout + fetch wrapper in frontend/src/lib/api.ts and frontend/src/app/layout.tsx
- [x] T017 Implement frontend login page with JWT token management in frontend/src/app/(auth)/login/page.tsx

**Checkpoint**: All ORM models migrated, JWT auth working, APScheduler initialized — user story phases can now proceed.

---

## Phase 3: User Story 3 — 회원 등록 및 횟수권 관리 (Priority: P1)

**Goal**: 운영자가 회원을 등록하고 횟수권을 발급한다. 잔여 횟수 추적 및 잔여 0 시 예약 차단.

**Independent Test**: 회원 생성 → 횟수 5회 횟수권 발급 → GET /members/{id} 에서 잔여 5 확인. FR-001, FR-002.

### Tests for User Story 3 ⚠️ Write FIRST — ensure they FAIL before implementation

- [ ] T018 [P] [US3] Contract tests for POST/GET /members and POST/GET /members/{id}/session-passes in backend/tests/contract/test_members.py
- [ ] T019 [P] [US3] Integration tests for member CRUD, session pass issuance, and FR-009 depletion guard in backend/tests/integration/test_member_service.py

### Implementation for User Story 3

- [ ] T020 [P] [US3] Create Pydantic v2 request/response schemas for Member and SessionPass in backend/app/schemas/member.py
- [ ] T021 [US3] Implement MemberService (create, list, get, update, deactivate, issue_pass, get_passes) in backend/app/services/member_service.py (depends on T020)
- [ ] T022 [US3] Implement Members API endpoints (GET/POST /members, GET/PATCH /members/{id}, POST/GET /members/{id}/session-passes) in backend/app/api/v1/members.py (depends on T021)
- [ ] T023 [US3] Add FR-009 guard: reject booking creation when active session pass remaining = 0 in backend/app/services/member_service.py (SELECT FOR UPDATE, depends on T021)
- [ ] T024 [US3] Build frontend Members list page with search/filter in frontend/src/app/members/page.tsx (depends on T022)
- [ ] T025 [US3] Build frontend session pass issuance form component in frontend/src/components/SessionPassForm.tsx (depends on T024)

**Checkpoint**: Member registration + session pass issuance fully functional and testable independently.

---

## Phase 4: User Story 4 — 예약 생성·조회·취소 (캘린더 뷰) (Priority: P1)

**Goal**: 운영자/트레이너가 캘린더 뷰에서 예약을 생성·조회·취소한다. 중복 예약 자동 거부, 취소 정책 자동 적용.

**Independent Test**: 캘린더에서 슬롯 클릭 → 예약 생성 → 동일 슬롯 재시도 시 409 → 취소 → 상태 변경 확인. FR-003, FR-004, FR-008.

### Tests for User Story 4 ⚠️ Write FIRST — ensure they FAIL before implementation

- [ ] T026 [P] [US4] Contract tests for POST/GET /bookings, POST /bookings/{id}/cancel in backend/tests/contract/test_bookings.py
- [ ] T027 [P] [US4] Integration tests for booking creation, duplicate rejection (FR-004), cancellation policy (FR-008) in backend/tests/integration/test_booking_service.py

### Implementation for User Story 4

- [ ] T028 [P] [US4] Create Pydantic v2 schemas for Booking, BookingCreate, CancellationLog in backend/app/schemas/booking.py
- [ ] T029 [US4] Implement BookingService (create with duplicate check + FR-009 guard, list, get, cancel with policy enforcement + CancellationLog) in backend/app/services/booking_service.py (depends on T028)
- [ ] T030 [US4] Implement Bookings API endpoints (GET/POST /bookings, GET /bookings/{id}, POST /bookings/{id}/cancel) in backend/app/api/v1/bookings.py (depends on T029)
- [ ] T031 [US4] Build frontend booking calendar view with @fullcalendar/react (month/week view, slot click to create) in frontend/src/app/bookings/page.tsx (depends on T030)
- [ ] T032 [US4] Build booking creation modal + cancel action with confirmation dialog in frontend/src/components/BookingModal.tsx (depends on T031)

**Checkpoint**: Booking CRUD + calendar view fully functional. Duplicate prevention and cancellation policy enforced.

---

## Phase 5: User Story 1 — 운영자 노쇼 처리 및 횟수권 자동 차감 (Priority: P1) 🎯 MVP Core

**Goal**: 운영자가 예약을 "노쇼"로 표시 → 횟수권 1회 자동 차감 + NoShowLog(타임스탬프·처리자) 기록. 중복 노쇼 방지.

**Independent Test**: 운영자 로그인 → 예약 노쇼 처리 → remaining_sessions 1 감소 + NoShowLog 생성 확인. 동일 예약 재처리 시 409 반환. FR-007.

### Tests for User Story 1 ⚠️ Write FIRST — ensure they FAIL before implementation

- [ ] T033 [P] [US1] Contract tests for POST /bookings/{id}/noshow (success + duplicate 409) in backend/tests/contract/test_noshow.py
- [ ] T034 [P] [US1] Integration tests for noshow processing with SELECT FOR UPDATE concurrency safety in backend/tests/integration/test_noshow_service.py

### Implementation for User Story 1

- [ ] T035 [US1] Implement NoShowService (mark_noshow with SELECT FOR UPDATE session deduction, NoShowLog creation, duplicate guard via UNIQUE(booking_id)) in backend/app/services/noshow_service.py (depends on T033, T034)
- [ ] T036 [US1] Implement POST /bookings/{id}/noshow endpoint returning booking + noshow_log + remaining_sessions in backend/app/api/v1/bookings.py (depends on T035)
- [ ] T037 [US1] Add noshow action button + confirmation dialog on calendar booking cards in frontend/src/components/NoShowButton.tsx (depends on T036)

**Checkpoint**: Noshow processing fully functional with atomic session deduction. Duplicate prevention confirmed.

---

## Phase 6: User Story 2 — 자동 예약 리마인드 발송 (Priority: P1)

**Goal**: APScheduler가 예약 24h·3h 전 자동으로 알림톡(우선) → SMS(폴백) 발송. 발송 실패 시 대시보드 표시. 중복 발송 방지. SOLAPI 키 미설정 시 graceful degrade.

**Independent Test**: pytest tests/integration/test_reminder_scheduler.py — 예약 생성 → 발송 트리거 → ReminderLog.status='sent' 확인. FR-005, FR-006.

### Tests for User Story 2 ⚠️ Write FIRST — ensure they FAIL before implementation

- [ ] T038 [P] [US2] Integration tests for reminder scheduling, dedup check (no double-send), and ReminderLog state transitions in backend/tests/integration/test_reminder_scheduler.py
- [ ] T039 [P] [US2] Unit tests for NotificationService (alimtalk→SMS fallback, graceful degrade when keys absent) in backend/tests/unit/test_notification_service.py

### Implementation for User Story 2

- [ ] T040 [US2] Implement NotificationService with SOLAPI SDK (alimtalk send + 1 retry + SMS fallback, ReminderLog update, graceful degrade when SOLAPI_API_KEY absent) in backend/app/services/notification_service.py (depends on T039)
- [ ] T041 [US2] Implement ReminderService (schedule_reminders for new booking, cancel_reminders on cancellation, dedup via UNIQUE(booking_id, scheduled_at, channel)) in backend/app/services/reminder_service.py (depends on T040)
- [ ] T042 [US2] Wire APScheduler jobs to booking lifecycle (schedule on create, cancel on cancellation) in backend/app/scheduler/reminder_jobs.py (depends on T041, T015)
- [ ] T043 [US2] Display reminder failure alerts (ReminderLog.status='failed') on frontend dashboard page in frontend/src/app/dashboard/page.tsx (depends on T042)

**Checkpoint**: Auto-reminder pipeline operational. Alimtalk→SMS fallback and graceful degrade verified.

---

## Phase 7: User Story 5 — 회원용 웹 예약·취소 링크 (Priority: P2)

**Goal**: 회원이 앱 없이 공유 링크로 가용 슬롯 조회 + 예약·취소. 운영자 캘린더에 즉시 반영.

**Independent Test**: 공유 링크 접속 → 가용 슬롯 목록 조회 → 슬롯 선택 → 예약 완료 → 운영자 캘린더 반영 확인. FR-010.

### Tests for User Story 5 ⚠️ Write FIRST — ensure they FAIL before implementation

- [ ] T044 [P] [US5] Contract tests for GET /book/{token}/slots and POST /book/{token}/bookings (slot conflict 409) in backend/tests/contract/test_member_booking.py
- [ ] T045 [P] [US5] Integration tests for member self-service booking + concurrent slot conflict in backend/tests/integration/test_member_booking_service.py

### Implementation for User Story 5

- [ ] T046 [US5] Implement public booking endpoints (GET /book/{token}/slots — available only, POST /book/{token}/bookings — name+phone auth) in backend/app/api/v1/member_booking.py (depends on T044, T045)
- [ ] T047 [US5] Build member web booking page (slot list + booking form + cancel flow) in frontend/src/app/book/[token]/page.tsx (depends on T046)

**Checkpoint**: Member self-service booking works end-to-end without app install.

---

## Phase 8: User Story 6 — 노쇼·취소 대시보드 (Priority: P2)

**Goal**: 운영자가 시설·트레이너별 노쇼율·취소율·리마인드 발송 성공률을 기간 필터로 조회해 ROI 가시화.

**Independent Test**: 1주일치 노쇼/취소 데이터 존재 → GET /dashboard/stats?start=…&end=… → noshow_rate·cancellation_rate·reminder_success_rate + by_trainer 수치 확인. FR-011.

### Tests for User Story 6 ⚠️ Write FIRST — ensure they FAIL before implementation

- [ ] T048 [P] [US6] Contract tests for GET /dashboard/stats with date range and trainer_id filter in backend/tests/contract/test_dashboard.py
- [ ] T049 [P] [US6] Integration tests for dashboard stat calculations (noshow_rate, cancellation_rate, reminder_success_rate) in backend/tests/integration/test_dashboard_service.py

### Implementation for User Story 6

- [ ] T050 [US6] Implement DashboardService (noshow_rate, cancellation_rate, reminder_success_rate, breakdown by trainer for date range) in backend/app/services/dashboard_service.py (depends on T048, T049)
- [ ] T051 [US6] Implement GET /dashboard/stats endpoint in backend/app/api/v1/dashboard.py (depends on T050)
- [ ] T052 [US6] Build dashboard page with period filter + metric cards + trainer breakdown table in frontend/src/app/dashboard/page.tsx (depends on T051)

**Checkpoint**: Dashboard ROI metrics visible with date-range and trainer filtering.

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Validation, performance, security, and E2E tests across all stories

- [ ] T053 [P] Run all quickstart.md validation scenarios (S1–S4) against running stack and fix any gaps
- [ ] T054 [P] Performance benchmark: API p95 ≤200ms for CRUD endpoints with pytest-benchmark in backend/tests/
- [ ] T055 Security hardening audit (CORS config, auth header validation, Pydantic input boundary checks, no secrets in logs) across backend/app/
- [ ] T056 [P] Frontend E2E tests (Playwright) for golden paths: login → member create → booking → noshow in frontend/tests/e2e/
- [ ] T057 [P] Update .env.example with all required (DATABASE*URL, SECRET_KEY) and optional (SOLAPI*\*) variables
- [ ] T058 [P] Add FR-013 security event logging (auth events, noshow processing, permission changes) audit pass across backend/app/

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 — **BLOCKS all user story phases**
- **US3 Members (Phase 3)**: Depends on Foundational — first buildable story (data foundation)
- **US4 Bookings (Phase 4)**: Depends on Foundational + US3 (needs Member entity) — second buildable story
- **US1 NoShow (Phase 5)**: Depends on US3 + US4 (needs Booking + SessionPass)
- **US2 Reminders (Phase 6)**: Depends on US4 (needs Booking lifecycle)
- **US5 Web Booking (Phase 7)**: Depends on US4 (needs Booking CRUD) — P2
- **US6 Dashboard (Phase 8)**: Depends on US1 + US2 + US4 (needs noshow/reminder data) — P2
- **Polish (Phase 9)**: Depends on all desired stories complete

### User Story Build Order

| Build Order | Story Label | Story Title                   | Spec Priority | Depends On    |
| ----------- | ----------- | ----------------------------- | ------------- | ------------- |
| 1st         | US3         | 회원 등록 및 횟수권 관리      | P1            | Foundational  |
| 2nd         | US4         | 예약 생성·조회·취소           | P1            | US3           |
| 3rd         | US1         | 노쇼 처리 및 횟수권 자동 차감 | P1            | US3, US4      |
| 4th         | US2         | 자동 예약 리마인드 발송       | P1            | US4           |
| 5th         | US5         | 회원용 웹 예약·취소 링크      | P2            | US4           |
| 6th         | US6         | 노쇼·취소 대시보드            | P2            | US1, US2, US4 |

### Within Each User Story

1. Tests MUST be written and FAIL before any implementation (§2.1 Red-Green)
2. Schemas → Services → API endpoints → Frontend
3. Integration/contract tests before unit tests (§2.2)
4. Story complete and independently testable before moving to next

### Parallel Opportunities

- Setup tasks T003–T006: all parallel
- Foundational T010, T012, T015, T016 can run in parallel (different files)
- Test tasks within a story (T018+T019, T026+T027, etc.) can run in parallel
- Schemas within a story can be parallel where files differ
- Once Foundational is complete: US3 and US4 tests can start in parallel
- US1 and US2 tests can start in parallel once US3+US4 are complete
- US5 and US6 tests can start in parallel

---

## Parallel Example: User Story 3 (Members)

```bash
# Step 1 — Write failing tests in parallel:
Task T018: Contract tests for Members API in backend/tests/contract/test_members.py
Task T019: Integration tests for MemberService in backend/tests/integration/test_member_service.py

# Step 2 — Schema (parallel, different file):
Task T020: Pydantic schemas in backend/app/schemas/member.py

# Step 3 — Service then API (sequential):
Task T021: MemberService in backend/app/services/member_service.py
Task T022: Members API endpoints in backend/app/api/v1/members.py

# Step 4 — Frontend (parallel):
Task T024: Members list page
Task T025: SessionPassForm component
```

---

## Implementation Strategy

### MVP Scope (User Story 1 Core Value — requires US3 + US4 first)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL — blocks everything)
3. Complete Phase 3: US3 Members + Session Passes
4. Complete Phase 4: US4 Booking CRUD + Calendar
5. Complete Phase 5: US1 NoShow Processing
6. **STOP and VALIDATE**: Run quickstart.md S1–S4 scenarios
7. **Demo-ready**: Core noshow penalty automation works end-to-end

### Full P1 Delivery

1. MVP above → Phase 6: US2 Auto Reminders (completes all P1 stories)
2. Run full test suite: `cd backend && pytest tests/ -v --cov=app`
3. Run E2E: `cd frontend && npx playwright test`

### Incremental P2 Extension

1. P1 complete → Add Phase 7: US5 Member web booking
2. Data accumulates → Add Phase 8: US6 Dashboard
3. Each addition is independently deployable

---

## Notes

- `[P]` tasks target different files with no incomplete-task dependencies — safe to parallelize
- `[USX]` labels map directly to user stories in spec.md for traceability
- Constitution §2 (Test-First) is mandatory: red → green order enforced per story
- SOLAPI graceful degrade: tests must cover key-absent path (ReminderLog.status='skipped')
- SELECT FOR UPDATE used in T023 (session pass depletion) and T035 (noshow deduction) — test concurrent scenarios
- Stop hook (`scripts/end-of-turn-check.sh`) blocks 'done' declarations if typecheck/lint/test fail
- Commit after each task or logical group; no giant batch commits
