# Quickstart & Validation Guide: NoShowGuard

**Feature**: 001-pt-noshow-guard | **Date**: 2026-06-07

---

## 전제 조건

- Python 3.11+, Node.js 20+, Docker Compose 2.x
- `.env` 파일 구성 (`.env.example` 복사 후 작성)
- SOLAPI 키는 알림 테스트 시에만 필요 (없으면 graceful degrade)

---

## 환경 구성

```bash
cp .env.example .env
# .env 편집: DATABASE_URL, SECRET_KEY 필수; SOLAPI_* 선택

docker compose up -d db          # PostgreSQL 16 기동

cd backend
pip install -r requirements.txt
alembic upgrade head              # 마이그레이션

cd ../frontend
npm install
```

---

## 실행

```bash
# 백엔드 (http://localhost:8000)
cd backend && uvicorn app.main:app --reload

# 프론트엔드 (http://localhost:3000)
cd frontend && npm run dev
```

OpenAPI 문서: `http://localhost:8000/docs`

---

## 시나리오별 검증

### S1: 회원 등록 + 횟수권 발급 (FR-001, FR-002)

```bash
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@test.com","password":"test1234"}' | jq -r .access_token)

MEMBER=$(curl -s -X POST http://localhost:8000/api/v1/members \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"홍길동","phone":"010-1234-5678"}')
MEMBER_ID=$(echo $MEMBER | jq -r .id)

curl -s -X POST "http://localhost:8000/api/v1/members/$MEMBER_ID/session-passes" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"total_sessions":5}'
# → remaining_sessions: 5
```

**기대 결과**: 회원 목록 조회 시 표시, 횟수권 잔여 5.

---

### S2: 예약 생성 + 중복 거부 (FR-003, FR-004)

```bash
# 예약 생성 → 201
curl -X POST http://localhost:8000/api/v1/bookings \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"member_id":"<MEMBER_ID>","trainer_id":"<TRAINER_ID>",
       "starts_at":"2026-06-10T10:00:00+09:00","ends_at":"2026-06-10T11:00:00+09:00"}'

# 동일 트레이너·슬롯 재시도 → 409
```

---

### S3: 노쇼 처리 → 횟수 차감 (FR-007, User Story 1)

```bash
# 노쇼 처리 → remaining_sessions 1 감소, NoShowLog 생성
curl -X POST "http://localhost:8000/api/v1/bookings/$BOOKING_ID/noshow" \
  -H "Authorization: Bearer $TOKEN"

# 동일 예약 재처리 → 409 (중복 차감 없음)
```

---

### S4: 횟수권 소진 시 예약 차단 (FR-009)

```bash
# remaining_sessions = 0 인 회원으로 예약 시도 → 422
# Response: {"detail": "횟수권 충전 필요"}
```

---

### S5: 리마인드 발송 통합 테스트 (FR-005, FR-006)

```bash
cd backend
pytest tests/integration/test_reminder_scheduler.py -v
# 테스트 DB에서 예약 생성 → 발송 트리거 → ReminderLog.status 검증
```

---

## 자동화 테스트 실행

```bash
# 백엔드 (unit + integration + contract)
cd backend
pytest tests/ -v --cov=app --cov-report=term-missing

# 프론트엔드
cd frontend
npm run test          # Vitest
npx playwright test   # E2E
```

---

## 참조

- API 계약: [contracts/api.md](./contracts/api.md)
- 알림 채널 계약: [contracts/notification.md](./contracts/notification.md)
- 데이터 모델: [data-model.md](./data-model.md)
- 구현 계획: [plan.md](./plan.md)
