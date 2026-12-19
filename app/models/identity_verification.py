from datetime import datetime
from sqlalchemy import DateTime, String, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base
from app.models.base import UUIDMixin

class IdentityVerification(Base, UUIDMixin):
    __tablename__ = "identity_verifications"
    booking_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("bookings.id"), nullable=False)
    guest_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("guests.id"), nullable=False)
    method: Mapped[str] = mapped_column(String(50), default="in_person")
    result: Mapped[str] = mapped_column(String(50), default="verified")
    verified_by: Mapped[str] = mapped_column(String(100), nullable=False)
    verified_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
