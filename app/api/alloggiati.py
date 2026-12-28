from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from datetime import date, timedelta
from app.database import get_db
from app.models.booking import Booking
from app.services.alloggiati_exporter import generate_file
from app.services.storage import upload_bytes

router = APIRouter(prefix="/api/bookings", tags=["alloggiati"])


@router.get("/{booking_id}/alloggiati-export")
def export_alloggiati(booking_id: str, db: Session = Depends(get_db)):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        return {"error": "Prenotazione non trovata"}

    today = date.today()
    if booking.check_in_date not in (today, today - timedelta(days=1)):
        return {
            "validationStatus": "error",
            "errors": [{
                "field": "check_in_date",
                "code": "INVALID_ARRIVAL_DATE",
                "message": "La data di arrivo deve essere oggi o ieri",
            }],
            "fileUrl": None,
        }

    guests = booking.guests
    if not guests:
        return {"validationStatus": "error", "errors": [{"message": "Nessun ospite"}], "fileUrl": None}

    try:
        file_content = generate_file(booking, guests)
        url = upload_bytes(
            file_content.encode("utf-8"),
            f"exports/{booking_id}-alloggiati.txt",
            "text/plain; charset=utf-8",
        )

        booking.alloggiati_web_status = "exported"
        db.commit()

        return {
            "validationStatus": "ok",
            "errors": [],
            "fileUrl": url,
            "rowCount": len(guests),
        }
    except Exception as e:
        return {"error": str(e)}

        
        from fastapi.responses import StreamingResponse
from app.services.storage import download_bytes


@router.get("/{booking_id}/alloggiati-download")
def download_alloggiati(booking_id: str):
    try:
        from app.services import storage
        path = f"s3://{storage.bucket}/exports/{booking_id}-alloggiati.txt"
        content = download_bytes(path)
        return StreamingResponse(
            iter([content]),
            media_type="text/plain; charset=utf-8",
            headers={"Content-Disposition": f"attachment; filename=alloggiati_{booking_id}.txt"},
        )
    except Exception as e:
        return {"error": str(e)}

from pydantic import BaseModel

class MarkSubmitted(BaseModel):
    protocol_number: str | None = None

@router.post("/{booking_id}/mark-submitted")
def mark_submitted(booking_id: str, payload: MarkSubmitted, db: Session = Depends(get_db)):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        return {"error": "Prenotazione non trovata"}
    booking.alloggiati_web_status = "submitted"
    db.commit()
    return {"status": "submitted"}
