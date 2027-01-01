from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.booking import Booking
from app.models.receipt import Receipt
from app.models.document_photo import DocumentPhoto
from app.services.auth import require_role

router = APIRouter(prefix="/api/compliance", tags=["compliance"])


@router.get("")
def get_compliance(
    filter: str | None = Query(None, pattern="^(compliant|attention|anomaly)$"),
    db: Session = Depends(get_db),
    user: dict = Depends(require_role("host", "operator")),
):
    bookings = db.query(Booking).order_by(Booking.check_in_date.desc()).all()

    items = []
    for b in bookings:
        receipt = db.query(Receipt).filter(Receipt.booking_id == b.id).first()
        pending_photos = db.query(DocumentPhoto).filter(
            DocumentPhoto.guest_id.in_([g.id for g in b.guests]),
            DocumentPhoto.deleted_at.is_(None),
        ).count()
        photos_deleted = pending_photos == 0

        identity_ok = all(
            g.identity_verification_status == "verified" for g in b.guests
        ) if b.guests else False
        data_sent = b.alloggiati_web_status == "submitted"
        receipt_ok = receipt is not None and (
            receipt.retention_until is None or receipt.retention_until >= date.today()
        )

        indicators = {
            "identity_verified": identity_ok,
            "data_sent": data_sent,
            "receipt_retained": receipt_ok,
            "photos_deleted": photos_deleted,
        }

        if all(indicators.values()):
            status = "compliant"
        elif any(v is False for v in indicators.values()):
            status = "anomaly"
        else:
            status = "attention"

        if filter and status != filter:
            continue

        guest = b.guests[0] if b.guests else None
        items.append({
            "booking_id": str(b.id),
            "guest_name": f"{guest.last_name} {guest.first_name}" if guest else "—",
            "check_in_date": b.check_in_date.strftime("%d/%m/%Y"),
            "status": status,
            "indicators": indicators,
            "receipt_retention_until": receipt.retention_until.isoformat() if receipt and receipt.retention_until else None,
        })

    summary = {
        "compliant": sum(1 for i in items if i["status"] == "compliant"),
        "attention": sum(1 for i in items if i["status"] == "attention"),
        "anomaly": sum(1 for i in items if i["status"] == "anomaly"),
    }

    return {"summary": summary, "items": items}
