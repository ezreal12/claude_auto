# Data Model: NoShowGuard

**Feature**: 001-pt-noshow-guard | **Date**: 2026-06-07

---

## Entity Relationship Overview

```
Facility (1) ─────────── (N) Staff
    │                         │
    └──── (N) Member          │ (trainer)
               │              │
               └── (N) SessionPass
               │
               └── (N) Booking ────── (1) Staff
                        │
                        ├── (0..1) NoShowLog
                        ├── (0..N) ReminderLog
                        └── (0..1) CancellationLog
```

---

## Entities

### Facility

헬스장·PT 스튜디오 1개 시설.

| Field                       | Type         | Constraints                 | Notes                     |
| --------------------------- | ------------ | --------------------------- | ------------------------- |
| id                          | UUID         | PK                          |                           |
| name                        | VARCHAR(255) | NOT NULL                    | 시설명                    |
| reminder_hours              | JSONB        | NOT NULL, DEFAULT '[24, 3]' | 리마인드 설정 (시간 배열) |
| cancellation_deadline_hours | INT          | NOT NULL, DEFAULT 2         | 취소 마감 시간            |
| cancellation_deduct         | BOOLEAN      | NOT NULL, DEFAULT TRUE      | 마감 후 취소 시 차감 여부 |
| created_at                  | TIMESTAMPTZ  | NOT NULL                    |                           |
| updated_at                  | TIMESTAMPTZ  | NOT NULL                    |                           |

---

### Staff

시설 소속 운영자·트레이너.

| Field           | Type                       | Constraints                  | Notes                        |
| --------------- | -------------------------- | ---------------------------- | ---------------------------- |
| id              | UUID                       | PK                           |                              |
| facility_id     | UUID                       | FK → Facility, NOT NULL      |                              |
| email           | VARCHAR(255)               | UNIQUE, NOT NULL             | 로그인 ID                    |
| hashed_password | VARCHAR(255)               | NOT NULL                     | bcrypt                       |
| name            | VARCHAR(100)               | NOT NULL                     |                              |
| role            | ENUM('operator','trainer') | NOT NULL, DEFAULT 'operator' | MVP: 단일 권한 (P2에서 분리) |
| is_active       | BOOLEAN                    | NOT NULL, DEFAULT TRUE       |                              |
| created_at      | TIMESTAMPTZ                | NOT NULL                     |                              |

---

### Member

시설 소속 회원. 독립 계정 없음.

| Field       | Type         | Constraints             | Notes            |
| ----------- | ------------ | ----------------------- | ---------------- |
| id          | UUID         | PK                      |                  |
| facility_id | UUID         | FK → Facility, NOT NULL |                  |
| name        | VARCHAR(100) | NOT NULL                |                  |
| phone       | VARCHAR(20)  | NOT NULL                | 알림 수신 연락처 |
| is_active   | BOOLEAN      | NOT NULL, DEFAULT TRUE  |                  |
| created_at  | TIMESTAMPTZ  | NOT NULL                |                  |
| updated_at  | TIMESTAMPTZ  | NOT NULL                |                  |

**Unique**: (facility_id, phone) — 동일 시설 내 동일 연락처 중복 방지

---

### SessionPass

회원에게 발급된 횟수권.

| Field              | Type        | Constraints           | Notes     |
| ------------------ | ----------- | --------------------- | --------- |
| id                 | UUID        | PK                    |           |
| member_id          | UUID        | FK → Member, NOT NULL |           |
| issued_by          | UUID        | FK → Staff, NOT NULL  |           |
| total_sessions     | INT         | NOT NULL, CHECK > 0   | 발급 횟수 |
| remaining_sessions | INT         | NOT NULL, CHECK >= 0  | 잔여 횟수 |
| issued_at          | TIMESTAMPTZ | NOT NULL              |           |
| notes              | TEXT        | NULLABLE              |           |

**State transitions**:

- 발급 시: remaining_sessions = total_sessions
- 노쇼/차감 정책 취소 시: remaining_sessions -= 1 (SELECT FOR UPDATE)
- 잔여 0: 신규 예약 차단 (FR-009)

---

### Booking

PT 예약.

| Field           | Type                                               | Constraints                   | Notes          |
| --------------- | -------------------------------------------------- | ----------------------------- | -------------- |
| id              | UUID                                               | PK                            |                |
| facility_id     | UUID                                               | FK → Facility, NOT NULL       |                |
| member_id       | UUID                                               | FK → Member, NOT NULL         |                |
| trainer_id      | UUID                                               | FK → Staff, NOT NULL          |                |
| session_pass_id | UUID                                               | FK → SessionPass, NULLABLE    | 예약 시점 연결 |
| starts_at       | TIMESTAMPTZ                                        | NOT NULL                      |                |
| ends_at         | TIMESTAMPTZ                                        | NOT NULL                      |                |
| status          | ENUM('scheduled','completed','noshow','cancelled') | NOT NULL, DEFAULT 'scheduled' |                |
| created_by      | UUID                                               | FK → Staff, NOT NULL          |                |
| created_at      | TIMESTAMPTZ                                        | NOT NULL                      |                |
| updated_at      | TIMESTAMPTZ                                        | NOT NULL                      |                |

**Status transitions**:

- scheduled → noshow: 운영자 노쇼 처리 → NoShowLog 생성 + 횟수 차감
- scheduled → completed: 정상 완료
- scheduled → cancelled: CancellationLog 생성 + 취소 정책 차감 적용

**Unique constraint**: (trainer_id, starts_at) — 중복 예약 방지 (FR-004)

**Validation rules**:

- ends_at > starts_at
- starts_at은 과거 시각 불가 (신규 생성 시)
- member의 SessionPass remaining > 0 (FR-009)

---

### NoShowLog

노쇼 처리 이력.

| Field            | Type        | Constraints                    | Notes          |
| ---------------- | ----------- | ------------------------------ | -------------- |
| id               | UUID        | PK                             |                |
| booking_id       | UUID        | FK → Booking, UNIQUE, NOT NULL | 1예약 1노쇼    |
| processed_by     | UUID        | FK → Staff, NOT NULL           | 처리자         |
| processed_at     | TIMESTAMPTZ | NOT NULL                       |                |
| session_deducted | BOOLEAN     | NOT NULL                       | 차감 여부 기록 |

**UNIQUE(booking_id)**: 중복 노쇼 차감 방지 (FR-007, User Story 1 시나리오 2)

---

### ReminderLog

리마인드 발송 기록.

| Field         | Type                                      | Constraints                 | Notes          |
| ------------- | ----------------------------------------- | --------------------------- | -------------- |
| id            | UUID                                      | PK                          |                |
| booking_id    | UUID                                      | FK → Booking, NOT NULL      |                |
| scheduled_at  | TIMESTAMPTZ                               | NOT NULL                    | 발송 예정 시각 |
| sent_at       | TIMESTAMPTZ                               | NULLABLE                    | 실제 발송 시각 |
| channel       | ENUM('alimtalk','sms')                    | NOT NULL                    |                |
| status        | ENUM('pending','sent','failed','skipped') | NOT NULL, DEFAULT 'pending' |                |
| retry_count   | INT                                       | NOT NULL, DEFAULT 0         |                |
| error_message | TEXT                                      | NULLABLE                    |                |

**Unique**: (booking_id, scheduled_at, channel) — 동일 예약·시각·채널 중복 발송 방지 (FR-005)

---

### CancellationLog

취소 이력.

| Field            | Type        | Constraints                    | Notes               |
| ---------------- | ----------- | ------------------------------ | ------------------- |
| id               | UUID        | PK                             |                     |
| booking_id       | UUID        | FK → Booking, UNIQUE, NOT NULL |                     |
| cancelled_by     | UUID        | FK → Staff, NOT NULL           |                     |
| cancelled_at     | TIMESTAMPTZ | NOT NULL                       |                     |
| past_deadline    | BOOLEAN     | NOT NULL                       | 취소 마감 초과 여부 |
| session_deducted | BOOLEAN     | NOT NULL                       |                     |
| reason           | TEXT        | NULLABLE                       |                     |

---

## Indexes

```sql
-- 예약 조회 (캘린더 뷰)
CREATE INDEX idx_booking_trainer_time ON booking(trainer_id, starts_at);
CREATE INDEX idx_booking_member ON booking(member_id);
CREATE INDEX idx_booking_facility_time ON booking(facility_id, starts_at);

-- 리마인드 스케줄러 (발송 대기 조회)
CREATE INDEX idx_reminder_status_time ON reminder_log(status, scheduled_at)
  WHERE status = 'pending';

-- 횟수권 (회원별 활성 조회)
CREATE INDEX idx_session_pass_member ON session_pass(member_id)
  WHERE remaining_sessions > 0;
```
