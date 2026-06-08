import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID

from app.models.base import Base


class NoShowLog(Base):
    __tablename__ = "noshow_log"
    __table_args__ = (UniqueConstraint("booking_id", name="uq_noshow_booking"),)

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    booking_id = Column(UUID(as_uuid=True), ForeignKey("booking.id"), nullable=False)
    session_pass_id = Column(UUID(as_uuid=True), ForeignKey("session_pass.id"), nullable=False)
    staff_id = Column(UUID(as_uuid=True), ForeignKey("staff.id"), nullable=False)
    processed_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
