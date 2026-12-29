from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID, uuid4
from pydantic import BaseModel
from datetime import date
from app.database import get_db
from app.models.booking import Booking, BookingStatus
from app.services.auth import require_role

router = APIRouter(prefix="/api/bookings", tags=["bookings"])

class BookingCreate(BaseModel):
    property_id: str
    check_in_date: date
    check_out_date: date

@router.get("")
def list_bookings(db: Session = Depends(get_db), user: dict = Depends(require_role("host", "operator"))):
    bookings = db.query(Booking).all()
    result = []
    for b in bookings:
        result.append({
            "id": str(b.id),
            "property_id": str(b.property_id),
            "check_in_date": b.check_in_date.isoformat(),
            "check_out_date": b.check_out_date.isoformat(),
            "nights": b.nights,
            "status": b.status,
            "alloggiati_web_status": b.alloggiati_web_status,
            "guests": [
                {
                    "id": str(g.id),
                    "first_name": g.first_name,
                    "last_name": g.last_name,
                    "role": g.role,
                    "identity_verification_status": g.identity_verification_status,
                }
                for g in b.guests
            ],
        })
    return result

@router.post("")
def create_booking(p: BookingCreate, db: Session = Depends(get_db), user: dict = Depends(require_role("host", "operator"))):
    nights = (p.check_out_date - p.check_in_date).days
    b = Booking(id=uuid4(), property_id=UUID(p.property_id), check_in_date=p.check_in_date, check_out_date=p.check_out_date, nights=nights, status=BookingStatus.DRAFT.value)
    db.add(b); db.commit()
    return {"id": str(b.id)}
