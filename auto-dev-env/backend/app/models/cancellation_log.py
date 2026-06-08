import uuid
from datetime import datetime

from sqlalchemy import JSON, Column, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID

from app.models.base import Base


class CancellationLog(Base):
    __tablename__ = "cancellation_log"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    booking_id = Column(UUID(as_uuid=True), ForeignKey("booking.id"), nullable=False)
    staff_id = Column(UUID(as_uuid=True), ForeignKey("staff.id"), nullable=False)
    reason = Column(String(255), nullable=True)
    session_deducted = Column(JSON, nullable=False, default=False)
    cancelled_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
