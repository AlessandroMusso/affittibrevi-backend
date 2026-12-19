from datetime import date
from sqlalchemy import Date, String, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import UUIDMixin, TimestampMixin

class Guest(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "guests"
    booking_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("bookings.id"), nullable=False)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    sex: Mapped[str | None] = mapped_column(String(1))
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False)
    place_of_birth: Mapped[str | None] = mapped_column(String(100))
    citizenship: Mapped[str | None] = mapped_column(String(100))
    document_type: Mapped[str | None] = mapped_column(String(50))
    document_number: Mapped[str | None] = mapped_column(String(50))
    document_issue_place: Mapped[str | None] = mapped_column(String(100))
    role: Mapped[str] = mapped_column(String(50), nullable=False)
    alloggiati_web_status: Mapped[str] = mapped_column(String(50), default="pending")
    identity_verification_status: Mapped[str] = mapped_column(String(50), default="pending")
    booking = relationship("Booking", back_populates="guests")
    document_photos = relationship("DocumentPhoto", back_populates="guest", cascade="all, delete-orphan")
