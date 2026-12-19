from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID
from app.database import get_db
from app.models.booking import Booking, BookingStatus
from app.models.guest import Guest
from app.schemas.precheckin import PreCheckinRequest, PreCheckinResponse, GuestResult

router = APIRouter(prefix="/api/bookings", tags=["precheckin"])

@router.post("/{booking_id}/precheckin", response_model=PreCheckinResponse)
def precheckin(booking_id: UUID, payload: PreCheckinRequest, db: Session = Depends(get_db)):
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(404, "Prenotazione non trovata")
    results = []
    for g in payload.guests:
        guest = Guest(booking_id=booking_id, first_name=g.first_name, last_name=g.last_name, sex=g.sex, date_of_birth=g.date_of_birth, place_of_birth=g.place_of_birth, citizenship=g.citizenship, document_type=g.document_type, document_number=g.document_number, document_issue_place=g.document_issue_place, role=g.role, alloggiati_web_status="ready")
        db.add(guest)
        db.flush()
        results.append(GuestResult(guest_id=str(guest.id), alloggiati_web_ready=True, missing_fields=[]))
    booking.status = BookingStatus.PRE_CHECKIN_COMPLETED.value
    db.commit()
    return PreCheckinResponse(booking_id=str(booking_id), status=booking.status, guests=results)
