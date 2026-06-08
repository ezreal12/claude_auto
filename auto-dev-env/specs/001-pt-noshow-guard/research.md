# Research: NoShowGuard 기술 결정

**Feature**: 001-pt-noshow-guard | **Date**: 2026-06-07

---

## 1. Backend Framework

**Decision**: FastAPI 0.111 (Python 3.11)

**Rationale**:

- async/await 네이티브 지원 → APScheduler 동시 실행 안전
- Pydantic v2 내장 → §3.2 입력 검증 자동화
- OpenAPI 자동 생성 → §1.3 명시적 계약 무비용 달성
- 빠른 응답시간 (p95 ≤200ms 목표 달성 용이)

**Alternatives considered**:

- Django REST Framework: Admin UI는 편리하나 async 스케줄러 통합이 복잡. YAGNI(§1.2) 위반 우려.
- Express/NestJS: Next.js와 동일 언어지만, Python 비동기 생태계 우위 포기.

---

## 2. Background Scheduler

**Decision**: APScheduler 3.10 (PostgreSQL jobstore)

**Rationale**:

- Redis/Celery 인프라 불필요 → MVP 운영 단순화
- PostgreSQL jobstore로 재시작 후 잡 유지 (리마인드 누락 방지)
- ~100 시설 × 2 리마인드/예약 규모에서 충분한 성능
- 횟수권 차감은 DB 트랜잭션으로, 스케줄러는 알림 발송만 담당

**Alternatives considered**:

- Celery + Redis: 규모 확장성 우수하나 MVP에 과도한 인프라. 차기 버전 전환 경로 열어둠.
- FastAPI BackgroundTasks: 프로세스 재시작 시 잡 유실 → SC-003 위반 위험.
- Cron + DB polling: 단순하나 지연 정밀도 낮음 (1분 단위).

---

## 3. Frontend Framework

**Decision**: Next.js 14 (App Router, TypeScript)

**Rationale**:

- 단일 배포 단위로 운영 복잡도 최소화
- App Router + React Server Components → 초기 로딩 성능
- @fullcalendar/react로 예약 캘린더 구현
- shadcn/ui + Tailwind CSS로 빠른 UI 구성

**Alternatives considered**:

- Vite + React SPA: 별도 정적 호스팅 필요. MVP에서 불필요한 운영 분리.

---

## 4. 알림톡(KakaoTalk) / SMS 발송

**Decision**: SOLAPI Python SDK (CoolSMS/SOLAPI)

**Rationale**:

- 공식 유지보수 SDK (`pip install solapi`)
- 알림톡 + SMS를 단일 SDK로 처리 → 폴백 로직 단순화
- 한국 시장 점유율 1위 발송 대행사

**Fallback 로직**: 알림톡 실패 → 최대 1회 재시도 → SMS 자동 폴백 (동일 SDK)

**Alternatives considered**:

- Aligo REST API: 공식 Python SDK 없음, 직접 httpx 래핑 필요.
- Kakao Direct API: 카카오 비즈니스 파트너사 계약 필요, 소규모 MVP 진입 장벽 높음.

**키 없을 때**: SOLAPI 키가 환경변수에 없으면 알림 기능 비활성(graceful degrade) — spec Assumptions 조건 충족.

---

## 5. 동시성 안전 횟수권 차감

**Decision**: PostgreSQL `SELECT FOR UPDATE` + 트랜잭션

**Rationale**:

- 횟수권 차감은 read-modify-write 패턴 → 동시 노쇼 처리 시 이중 차감 위험
- `SELECT ... FOR UPDATE`로 row-level lock → 단순하고 검증된 패턴
- SQLAlchemy 2.0 async 세션과 완전 호환

---

## 6. 인증

**Decision**: JWT (python-jose) + bcrypt (passlib)

**Rationale**:

- Stateless → 백엔드 수평 확장 시 세션 스토어 불필요
- 표준 Bearer token → 프론트엔드 통합 단순

**Token 전략**: Access token 30분, Refresh token 7일 (HttpOnly cookie)

---

## 해결된 NEEDS CLARIFICATION 항목

| 항목              | 결정                                   |
| ----------------- | -------------------------------------- |
| Backend framework | FastAPI 0.111                          |
| Scheduler         | APScheduler 3.10 (PostgreSQL jobstore) |
| Frontend          | Next.js 14 (App Router)                |
| 알림 SDK          | SOLAPI (solapi PyPI 패키지)            |
| 동시성 제어       | SELECT FOR UPDATE                      |
| 인증              | JWT (python-jose + passlib)            |
