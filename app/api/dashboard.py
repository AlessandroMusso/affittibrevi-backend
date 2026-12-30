from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, timedelta
from app.database import get_db
from app.models.booking import Booking
from app.services.auth import require_role

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/alloggiati-status")
def get_alloggiati_status(
    db: Session = Depends(get_db),
    user: dict = Depends(require_role("host", "operator")),
):
    counts = dict(
        db.query(Booking.alloggiati_web_status, func.count(Booking.id))
        .group_by(Booking.alloggiati_web_status)
        .all()
    )
    summary = {
        "submitted": counts.get("submitted", 0),
        "pending": counts.get("pending", 0) + counts.get("exported", 0),
        "failed": counts.get("failed", 0),
    }

    bookings = db.query(Booking).order_by(Booking.check_in_date.asc()).all()
    today = date.today()

    items = []
    for b in bookings:
        guest = b.guests[0] if b.guests else None
        guest_name = f"{guest.last_name} {guest.first_name}" if guest else "—"
        is_urgent = b.check_in_date in (today, today - timedelta(days=1))

        items.append({
            "booking_id": str(b.id),
            "guest_name": guest_name,
            "check_in_date": b.check_in_date.strftime("%d/%m/%Y"),
            "status": b.alloggiati_web_status,
            "failure_reason": b.failure_reason,
            "failure_message": b.failure_message,
            "is_urgent": is_urgent,
        })

    return {
        "summary": summary,
        "items": items,
        "total": len(items),
    }
