from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from uuid import UUID
from app.database import get_db
from app.models.identity_verification import IdentityVerification
from app.models.booking import Booking, BookingStatus
from app.models.guest import Guest
from app.services.auth import require_role
from app.services.audit import record_audit
from pydantic import BaseModel

router = APIRouter(prefix="/api/bookings", tags=["identity"])


class HostConfirm(BaseModel):
    guest_id: UUID
    verified_by: str
    method: str = "in_person"


@router.post("/{booking_id}/identity/host-confirm")
def host_confirm(
    booking_id: UUID,
    payload: HostConfirm,
    db: Session = Depends(get_db),
    user: dict = Depends(require_role("host", "operator")),
):
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(404, "Prenotazione non trovata")

    guest = db.get(Guest, payload.guest_id)
    if not guest or guest.booking_id != booking_id:
        raise HTTPException(404, "Ospite non trovato")

    v = IdentityVerification(
        booking_id=booking_id,
        guest_id=payload.guest_id,
        method="in_person",
        result="verified",
        verified_by=payload.verified_by,
        verified_at=datetime.now(timezone.utc),
    )
    db.add(v)

    guest.identity_verification_status = "verified"

    all_verified = all(
        g.identity_verification_status == "verified" for g in booking.guests
    )
    if all_verified:
        booking.status = BookingStatus.IDENTITY_VERIFIED.value

    record_audit(
        db,
        user_id=user.get("sub"),
        role=user.get("app_metadata", {}).get("role"),
        action="identity_confirmed",
        booking_id=booking_id,
        result="ok",
        details={
            "guest_id": str(payload.guest_id),
            "method": payload.method,
            "verified_by": payload.verified_by,
        },
    )

    db.commit()

    return {
        "result": "verified",
        "booking_status": booking.status,
    }
