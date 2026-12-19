from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db

router = APIRouter(prefix="/api/bookings", tags=["alloggiati"])

@router.get("/{booking_id}/alloggiati-export")
def export_alloggiati(booking_id: str, db: Session = Depends(get_db)):
    return {"status": "ok"}
