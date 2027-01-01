import os
from datetime import date, timedelta
from fastapi import FastAPI, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel
from uuid import uuid4
from sqlalchemy.orm import Session
from apscheduler.schedulers.background import BackgroundScheduler
from app.api import precheckin, bookings, alloggiati, dashboard, identity, audit, compliance
from app.database import Base, engine, SessionLocal, get_db
from app.models import Property, Booking, Guest, DocumentPhoto, IdentityVerification, Receipt, AuditLog
from app.models.property import Property as PropertyModel
from app.models.booking import Booking as BookingModel
from app.models.guest import Guest as GuestModel
from app.services.pdf_generator import generate_contract, generate_receipt
from app.services.storage import upload_bytes, download_bytes
from app.services.alloggiati_exporter import generate_file
from app.services.auth import require_role
from app.services.audit import record_audit
from app.jobs.reminders import check_and_send_reminders

app = FastAPI(title="Affitti Brevi API", version="0.1.0")

app.include_router(bookings.router)
app.include_router(precheckin.router)
app.include_router(alloggiati.router)
app.include_router(dashboard.router)
app.include_router(identity.router)
app.include_router(audit.router)
app.include_router(compliance.router)

Base.metadata.create_all(bind=engine)


class PropertyCreate(BaseModel):
    name: str
    address: str
    city: str | None = None
    region: str | None = None
    cin: str | None = None
    max_guests: int | None = None
    owner_name: str | None = None
    owner_cf: str | None = None
    owner_birth_place: str | None = None
    owner_birth_date: str | None = None
    owner_residence: str | None = None
    cadastral_foglio: str | None = None
    cadastral_particella: str | None = None
    cadastral_subalterno: str | None = None


@app.post("/api/properties")
def create_property(
    p: PropertyCreate,
    db: Session = Depends(get_db),
    user: dict = Depends(require_role("host", "operator")),
):
    owner_birth_date = date.fromisoformat(p.owner_birth_date) if p.owner_birth_date else None

    prop = PropertyModel(
        id=uuid4(),
        name=p.name,
        address=p.address,
        city=p.city,
        region=p.region,
        cin=p.cin,
        max_guests=p.max_guests,
        owner_name=p.owner_name,
        owner_cf=p.owner_cf,
        owner_birth_place=p.owner_birth_place,
        owner_birth_date=owner_birth_date,
        owner_residence=p.owner_residence,
        cadastral_foglio=p.cadastral_foglio,
        cadastral_particella=p.cadastral_particella,
        cadastral_subalterno=p.cadastral_subalterno,
    )
    db.add(prop)
    db.commit()
    db.refresh(prop)
    return {"id": str(prop.id), "name": prop.name}


@app.get("/api/properties")
def list_properties(
    db: Session = Depends(get_db),
    user: dict = Depends(require_role("host", "operator")),
):
    props = db.query(PropertyModel).all()
    return [
        {
            "id": str(p.id),
            "name": p.name,
            "address": p.address,
            "city": p.city,
            "region": p.region,
            "cin": p.cin,
            "max_guests": p.max_guests,
            "owner_name": p.owner_name,
            "owner_cf": p.owner_cf,
            "owner_birth_place": p.owner_birth_place,
            "owner_birth_date": p.owner_birth_date.isoformat() if p.owner_birth_date else None,
            "owner_residence": p.owner_residence,
            "cadastral_foglio": p.cadastral_foglio,
            "cadastral_particella": p.cadastral_particella,
            "cadastral_subalterno": p.cadastral_subalterno,
        }
        for p in props
    ]


@app.post("/api/bookings/{booking_id}/contract")
def create_contract(
    booking_id: str,
    db: Session = Depends(get_db),
    user: dict = Depends(require_role("host", "operator")),
):
    try:
        booking = db.query(BookingModel).filter(BookingModel.id == booking_id).first()
        if not booking:
            return {"error": "Prenotazione non trovata"}
        guest = booking.guests[0] if booking.guests else None
        if not guest:
            return {"error": "Nessun ospite"}
        pdf_bytes = generate_contract(booking, guest, booking.property)
        url = upload_bytes(pdf_bytes, f"contracts/{booking_id}.pdf", "application/pdf")

        record_audit(
            db,
            user_id=user.get("sub"),
            role=user.get("app_metadata", {}).get("role"),
            action="contract_generated",
            booking_id=booking.id,
            result="ok",
            details={"size": len(pdf_bytes)},
        )
        db.commit()

        return {"ok": True, "url": url, "size": len(pdf_bytes)}
    except Exception as e:
        return {"error": str(e)}


@app.get("/api/bookings/{booking_id}/contract-download")
def download_contract(
    booking_id: str,
    db: Session = Depends(get_db),
    user: dict = Depends(require_role("host", "operator")),
):
    try:
        booking = db.query(BookingModel).filter(BookingModel.id == booking_id).first()
        if not booking:
            return {"error": "Prenotazione non trovata"}
        from app.services import storage
        path = f"s3://{storage.bucket}/contracts/{booking_id}.pdf"
        pdf = download_bytes(path)
        return StreamingResponse(
            iter([pdf]),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=contratto_{booking_id}.pdf"},
        )
    except Exception as e:
        return {"error": str(e)}


@app.post("/api/bookings/{booking_id}/receipt")
def create_receipt(
    booking_id: str,
    db: Session = Depends(get_db),
    user: dict = Depends(require_role("host", "operator")),
):
    try:
        booking = db.query(BookingModel).filter(BookingModel.id == booking_id).first()
        if not booking:
            return {"error": "Prenotazione non trovata"}
        guest = booking.guests[0] if booking.guests else None
        if not guest:
            return {"error": "Nessun ospite"}
        pdf_bytes = generate_receipt(booking, guest, booking.property)
        url = upload_bytes(pdf_bytes, f"receipts/{booking_id}.pdf", "application/pdf")

        record_audit(
            db,
            user_id=user.get("sub"),
            role=user.get("app_metadata", {}).get("role"),
            action="receipt_generated",
            booking_id=booking.id,
            result="ok",
            details={"size": len(pdf_bytes)},
        )
        db.commit()

        return {"ok": True, "url": url, "size": len(pdf_bytes)}
    except Exception as e:
        return {"error": str(e)}


@app.get("/api/bookings/{booking_id}/receipt-download")
def download_receipt(
    booking_id: str,
    db: Session = Depends(get_db),
    user: dict = Depends(require_role("host", "operator")),
):
    try:
        booking = db.query(BookingModel).filter(BookingModel.id == booking_id).first()
        if not booking:
            return {"error": "Prenotazione non trovata"}
        from app.services import storage
        path = f"s3://{storage.bucket}/receipts/{booking_id}.pdf"
        pdf = download_bytes(path)
        return StreamingResponse(
            iter([pdf]),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=ricevuta_{booking_id}.pdf"},
        )
    except Exception as e:
        return {"error": str(e)}


@app.get("/health")
def health():
    return {"status": "ok"}


# Scheduler promemoria
scheduler = BackgroundScheduler()
scheduler.add_job(check_and_send_reminders, "interval", hours=1, id="reminders")
scheduler.start()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://affittibrevi-frontend.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
