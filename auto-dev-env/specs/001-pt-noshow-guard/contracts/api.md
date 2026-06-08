# API Contract: NoShowGuard REST API

**Version**: v1 | **Base URL**: `/api/v1` | **Auth**: Bearer JWT

---

## Authentication

### POST /auth/login

**Request**:

```json
{ "email": "string", "password": "string" }
```

**Response 200**:

```json
{ "access_token": "string", "token_type": "bearer" }
```

**Errors**: 401 (자격증명 불일치)

---

## Members

### GET /members

**Query**: `?q=string&is_active=bool&page=int&size=int`
**Response 200**: `{ "items": [Member], "total": int }`

### POST /members

**Request**: `{ "name": "string (required)", "phone": "string (required)" }`
**Response 201**: `Member`
**Errors**: 409 (phone 중복)

### GET /members/{id}

**Response 200**: `Member` (with active_pass_remaining)

### PATCH /members/{id}

**Request**: `{ "name"?, "phone"?, "is_active"? }`
**Response 200**: `Member`

---

## Session Passes

### POST /members/{id}/session-passes

**Request**: `{ "total_sessions": int, "notes"?: string }`
**Response 201**: `SessionPass`

### GET /members/{id}/session-passes

**Response 200**: `[SessionPass]`

---

## Bookings

### GET /bookings

**Query**: `?start=datetime&end=datetime&trainer_id=uuid&member_id=uuid`
**Response 200**: `[Booking]`

### POST /bookings

**Request**:

```json
{
  "member_id": "uuid",
  "trainer_id": "uuid",
  "starts_at": "datetime (ISO 8601)",
  "ends_at": "datetime (ISO 8601)"
}
```

**Response 201**: `Booking`
**Errors**:

- 409: 중복 예약 (FR-004)
- 422: 횟수권 잔여 0 (FR-009)

### GET /bookings/{id}

**Response 200**: `Booking`

### POST /bookings/{id}/noshow

**Response 200**: `{ "booking": Booking, "noshow_log": NoShowLog, "remaining_sessions": int }`
**Errors**:

- 409: 이미 노쇼 처리됨 (User Story 1 시나리오 2)
- 422: 상태가 'scheduled'가 아님

### POST /bookings/{id}/cancel

**Request**: `{ "reason"?: string }`
**Response 200**: `{ "booking": Booking, "cancellation_log": CancellationLog }`
**Errors**: 422 (이미 취소/완료/노쇼 상태)

---

## Dashboard

### GET /dashboard/stats

**Query**: `?start=date&end=date&trainer_id=uuid`
**Response 200**:

```json
{
  "noshow_rate": "float",
  "cancellation_rate": "float",
  "reminder_success_rate": "float",
  "by_trainer": [
    { "trainer_id": "uuid", "name": "string", "noshow_rate": "float" }
  ]
}
```

---

## Common Response Shapes

### Member

```json
{
  "id": "uuid",
  "name": "string",
  "phone": "string",
  "is_active": "bool",
  "active_pass_remaining": "int | null",
  "created_at": "datetime"
}
```

### Booking

```json
{
  "id": "uuid",
  "member": { "id": "uuid", "name": "string" },
  "trainer": { "id": "uuid", "name": "string" },
  "starts_at": "datetime",
  "ends_at": "datetime",
  "status": "scheduled | completed | noshow | cancelled",
  "created_at": "datetime"
}
```

### SessionPass

```json
{
  "id": "uuid",
  "member_id": "uuid",
  "total_sessions": "int",
  "remaining_sessions": "int",
  "issued_at": "datetime",
  "issued_by": { "id": "uuid", "name": "string" }
}
```

---

## Error Format

```json
{ "detail": "string | [{ field, message }]" }
```

| Status | Meaning                 |
| ------ | ----------------------- |
| 400    | 잘못된 요청             |
| 401    | 인증 필요               |
| 403    | 권한 없음               |
| 404    | 리소스 없음             |
| 409    | 충돌 (중복·이미 처리됨) |
| 422    | 비즈니스 규칙 위반      |
| 500    | 서버 오류               |
