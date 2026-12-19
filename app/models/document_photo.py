from datetime import datetime
from sqlalchemy import DateTime, String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import UUIDMixin

class DocumentPhoto(Base, UUIDMixin):
    __tablename__ = "document_photos"
    guest_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("guests.id"), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    side: Mapped[str] = mapped_column(String(1), nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    guest = relationship("Guest", back_populates="document_photos")
