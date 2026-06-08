import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, Enum, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
import enum

from app.models.base import Base


class ReminderStatus(str, enum.Enum):
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"
    SKIPPED = "skipped"


class ReminderChannel(str, enum.Enum):
    ALIMTALK = "alimtalk"
    SMS = "sms"


class ReminderLog(Base):
    __tablename__ = "reminder_log"
    __table_args__ = (
        UniqueConstraint(
            "booking_id", "scheduled_at", "channel", name="uq_reminder_booking_channel"
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    booking_id = Column(UUID(as_uuid=True), ForeignKey("booking.id"), nullable=False)
    channel = Column(Enum(ReminderChannel), nullable=False)
    scheduled_at = Column(DateTime(timezone=True), nullable=False)
    sent_at = Column(DateTime(timezone=True), nullable=True)
    status = Column(Enum(ReminderStatus), nullable=False, default=ReminderStatus.PENDING)
    error_message = Column(Text, nullable=True)
