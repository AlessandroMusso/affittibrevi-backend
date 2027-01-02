from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from uuid import UUID, uuid4
from pydantic import BaseModel
from datetime import date
import csv
import io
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
            "total_amount": str(b.total_amount) if b.total_amount else None,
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


@router.get("/export-csv")
def export_bookings_csv(
    db: Session = Depends(get_db),
    user: dict = Depends(require_role("host", "operator")),
):
    bookings = db.query(Booking).order_by(Booking.check_in_date.desc()).all()
    output = io.StringIO()
    output.write("\ufeff")
    writer = csv.writer(output)
    writer.writerow(["ID", "Ospite", "Check-in", "Check-out", "Notti", "Importo", "Stato", "Alloggiati Web"])
    for b in bookings:
        guest = b.guests[0] if b.guests else None
        guest_name = f"{guest.last_name} {guest.first_name}" if guest else ""
        writer.writerow([
            str(b.id),
            guest_name,
            b.check_in_date.strftime("%d/%m/%Y"),
            b.check_out_date.strftime("%d/%m/%Y"),
            b.nights,
            b.total_amount or "",
            b.status,
            b.alloggiati_web_status,
        ])
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="prenotazioni.csv"'},
    )


@router.post("")
def create_booking(p: BookingCreate, db: Session = Depends(get_db), user: dict = Depends(require_role("host", "operator"))):
    nights = (p.check_out_date - p.check_in_date).days
    b = Booking(id=uuid4(), property_id=UUID(p.property_id), check_in_date=p.check_in_date, check_out_date=p.check_out_date, nights=nights, status=BookingStatus.DRAFT.value)
    db.add(b); db.commit()
    return {"id": str(b.id)}
