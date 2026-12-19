import enum
from datetime import date
from decimal import Decimal
from sqlalchemy import Date, Integer, Numeric, String, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import UUIDMixin, TimestampMixin

class BookingStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    PRE_CHECKIN_COMPLETED = "PRE_CHECKIN_COMPLETED"
    AWAITING_IDENTITY_VERIFICATION = "AWAITING_IDENTITY_VERIFICATION"
    IDENTITY_VERIFIED = "IDENTITY_VERIFIED"
    CHECKED_IN = "CHECKED_IN"
    CHECKED_OUT = "CHECKED_OUT"
    ARCHIVED = "ARCHIVED"

class Booking(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "bookings"
    property_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("properties.id"), nullable=False)
    check_in_date: Mapped[date] = mapped_column(Date, nullable=False)
    check_out_date: Mapped[date] = mapped_column(Date, nullable=False)
    nights: Mapped[int] = mapped_column(Integer, nullable=False)
    total_amount: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    tourist_tax_amount: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    deposit_amount: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    status: Mapped[str] = mapped_column(String(50), nullable=False, default=BookingStatus.DRAFT.value)
    alloggiati_web_status: Mapped[str] = mapped_column(String(50), default="pending")
    failure_reason: Mapped[str | None] = mapped_column(String(100))
    failure_message: Mapped[str | None] = mapped_column(String(255))
    __table_args__ = (CheckConstraint("nights <= 30", name="ck_booking_nights_max_30"),)
    property = relationship("Property", back_populates="bookings")
    guests = relationship("Guest", back_populates="booking", cascade="all, delete-orphan")
    receipts = relationship("Receipt", back_populates="booking")
