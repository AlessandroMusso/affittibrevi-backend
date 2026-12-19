from sqlalchemy import String, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import UUIDMixin, TimestampMixin

class Property(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "properties"
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    address: Mapped[str] = mapped_column(Text(), nullable=False)
    city: Mapped[str | None] = mapped_column(String(100))
    region: Mapped[str | None] = mapped_column(String(100))
    cin: Mapped[str | None] = mapped_column(String(50))
    max_guests: Mapped[int | None] = mapped_column(Integer())
    bookings = relationship("Booking", back_populates="property")
