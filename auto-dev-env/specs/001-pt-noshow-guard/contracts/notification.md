# Notification Contract: NoShowGuard 알림 채널

**Version**: 1.0 | **Date**: 2026-06-07

---

## 채널 우선순위

1. **카카오 알림톡** (기본): SOLAPI SDK `send_alimtalk()`
2. **SMS** (폴백): 알림톡 재시도 실패 후 자동 전환

---

## 발송 흐름

```
시도 1: 알림톡 발송
  └─ 실패 → 재시도 1회 (알림톡)
       └─ 실패 → SMS 폴백 발송
            └─ 실패 → ReminderLog.status = 'failed'
                       운영자 대시보드 실패 알림 표시 (FR-006)
```

최대 재시도: 총 2회 시도 (알림톡 1 + SMS 1)

---

## 메시지 형식

### 알림톡 템플릿

```
[{facility_name}] PT 예약 리마인드
{member_name}님, {hours}시간 후 PT 예약이 있습니다.

일시: {date} {time}
트레이너: {trainer_name}

노쇼 시 횟수권 1회가 차감됩니다.
```

### SMS 텍스트 (90바이트 이하)

```
[{facility_name}] {hours}시간 후 PT({trainer_name}). 노쇼시 1회 차감.
```

---

## 환경변수

| 변수                    | 설명                       | 필수             |
| ----------------------- | -------------------------- | ---------------- |
| `SOLAPI_API_KEY`        | SOLAPI API 키              | 알림 활성화 시   |
| `SOLAPI_API_SECRET`     | SOLAPI API 시크릿          | 알림 활성화 시   |
| `SOLAPI_SENDER`         | 발신자 전화번호            | 알림 활성화 시   |
| `KAKAO_CHANNEL_ID`      | 카카오 비즈 채널 ID        | 알림톡 활성화 시 |
| `KAKAO_TEMPLATE_ID_24H` | 24시간 전 알림톡 템플릿 ID | 알림톡 활성화 시 |
| `KAKAO_TEMPLATE_ID_3H`  | 3시간 전 알림톡 템플릿 ID  | 알림톡 활성화 시 |

**키 미설정 시**: graceful degrade — 발송 스킵, `ReminderLog.status = 'skipped'` 기록.

---

## ReminderLog 상태 전이

| status  | 의미                                          |
| ------- | --------------------------------------------- |
| pending | 발송 대기 (APScheduler 잡 등록됨)             |
| sent    | 최종 전달 성공 (알림톡 또는 SMS)              |
| failed  | 최대 재시도 후 모든 채널 실패 → 대시보드 표시 |
| skipped | 환경변수 미설정 또는 과거 시각 리마인드 스킵  |
