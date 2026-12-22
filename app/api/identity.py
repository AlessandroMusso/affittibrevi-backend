from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from uuid import UUID
from app.database import get_db
from app.models.identity_verification import IdentityVerification
from app.models.booking import Booking, BookingStatus
from pydantic import BaseModel

router = APIRouter(prefix="/api/bookings", tags=["identity"])

class HostConfirm(BaseModel):
    guest_id: UUID
    verified_by: str
    method: str = "in_person"

@router.post("/{booking_id}/identity/host-confirm")
def host_confirm(booking_id: UUID, payload: HostConfirm, db: Session = Depends(get_db)):
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(404, "Prenotazione non trovata")

    v = IdentityVerification(
        booking_id=booking_id,
        guest_id=payload.guest_id,
        method="in_person",
        result="verified",
        verified_by=payload.verified_by,
        verified_at=datetime.now(timezone.utc),
    )
    db.add(v)

    # Aggiorna lo stato della prenotazione
    booking.status = BookingStatus.IDENTITY_VERIFIED.value
    db.commit()

    return {"result": "verified", "booking_status": booking.status}
