from datetime import date, datetime
from sqlalchemy import Date, DateTime, Integer, String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import UUIDMixin, TimestampMixin

class Receipt(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "receipts"
    booking_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("bookings.id"), nullable=False)
    protocol_number: Mapped[str | None] = mapped_column(String(100))
    schedine_count: Mapped[int | None] = mapped_column(Integer)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    downloaded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    retention_until: Mapped[date | None] = mapped_column(Date)
    booking = relationship("Booking", back_populates="receipts")
