from sqlalchemy import String, Integer, Text, Date
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class Property(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "properties"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    address: Mapped[str] = mapped_column(Text, nullable=False)
    city: Mapped[str | None] = mapped_column(String(100))
    region: Mapped[str | None] = mapped_column(String(100))
    cin: Mapped[str | None] = mapped_column(String(50))
    max_guests: Mapped[int | None] = mapped_column(Integer)

    # Dati locatore
    owner_name: Mapped[str | None] = mapped_column(String(255))
    owner_cf: Mapped[str | None] = mapped_column(String(16))
    owner_birth_place: Mapped[str | None] = mapped_column(String(100))
    owner_birth_date: Mapped[Date | None] = mapped_column(Date)
    owner_residence: Mapped[str | None] = mapped_column(Text)

    # Dati catastali
    cadastral_foglio: Mapped[str | None] = mapped_column(String(20))
    cadastral_particella: Mapped[str | None] = mapped_column(String(20))
    cadastral_subalterno: Mapped[str | None] = mapped_column(String(20))

    bookings = relationship("Booking", back_populates="property")
