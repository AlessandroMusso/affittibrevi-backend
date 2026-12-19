from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from uuid import UUID, uuid4
from pydantic import BaseModel
from datetime import date
from app.database import get_db
from app.models.booking import Booking, BookingStatus

router = APIRouter(prefix="/api/bookings", tags=["bookings"])

class BookingCreate(BaseModel):
    property_id: str
    check_in_date: date
    check_out_date: date

@router.get("")
def list_bookings(db: Session = Depends(get_db)):
    return db.query(Booking).all()

@router.post("")
def create_booking(p: BookingCreate, db: Session = Depends(get_db)):
    nights = (p.check_out_date - p.check_in_date).days
    b = Booking(id=uuid4(), property_id=UUID(p.property_id), check_in_date=p.check_in_date, check_out_date=p.check_out_date, nights=nights, status=BookingStatus.DRAFT.value)
    db.add(b); db.commit()
    return {"id": str(b.id)}
