import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel
from uuid import uuid4
from datetime import date, timedelta
from app.api import precheckin, bookings, alloggiati, dashboard, identity
from app.database import Base, engine, SessionLocal
from app.models import Property, Booking, Guest, DocumentPhoto, IdentityVerification, Receipt, AuditLog
from app.models.property import Property as PropertyModel
from app.models.booking import Booking as BookingModel
from app.models.guest import Guest as GuestModel
from app.services.pdf_generator import generate_contract, generate_receipt
from app.services.storage import upload_bytes, download_bytes
from app.services.alloggiati_exporter import generate_file

app = FastAPI(title="Affitti Brevi API", version="0.1.0")

app.include_router(bookings.router)
app.include_router(precheckin.router)
app.include_router(alloggiati.router)
app.include_router(dashboard.router)
app.include_router(identity.router)

Base.metadata.create_all(bind=engine)


class PropertyCreate(BaseModel):
    name: str
    address: str
    city: str | None = None
    region: str | None = None
    cin: str | None = None
    max_guests: int | None = None


@app.post("/api/properties")
def create_property(p: PropertyCreate):
    db = SessionLocal()
    prop = PropertyModel(
        id=uuid4(),
        name=p.name,
        address=p.address,
        city=p.city,
        region=p.region,
        cin=p.cin,
        max_guests=p.max_guests,
    )
    db.add(prop)
    db.commit()
    db.refresh(prop)
    db.close()
    return {"id": str(prop.id), "name": prop.name}


@app.get("/api/properties")
def list_properties():
    db = SessionLocal()
    props = db.query(PropertyModel).all()
    db.close()
    return [
        {
            "id": str(p.id),
            "name": p.name,
            "address": p.address,
            "city": p.city,
            "region": p.region,
            "cin": p.cin,
            "max_guests": p.max_guests,
        }
        for p in props
    ]


@app.post("/api/bookings/{booking_id}/contract")
def create_contract(booking_id: str):
    db = SessionLocal()
    try:
        booking = db.query(BookingModel).filter(BookingModel.id == booking_id).first()
        if not booking:
            return {"error": "Prenotazione non trovata"}
        guest = booking.guests[0] if booking.guests else None
        if not guest:
            return {"error": "Nessun ospite"}
        pdf_bytes = generate_contract(booking, guest, booking.property)
        url = upload_bytes(pdf_bytes, f"contracts/{booking_id}.pdf", "application/pdf")
        return {"ok": True, "url": url, "size": len(pdf_bytes)}
    except Exception as e:
        return {"error": str(e)}
    finally:
        db.close()


@app.get("/api/bookings/{booking_id}/contract-download")
def download_contract(booking_id: str):
    db = SessionLocal()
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
    finally:
        db.close()


@app.post("/api/bookings/{booking_id}/receipt")
def create_receipt(booking_id: str):
    db = SessionLocal()
    try:
        booking = db.query(BookingModel).filter(BookingModel.id == booking_id).first()
        if not booking:
            return {"error": "Prenotazione non trovata"}
        guest = booking.guests[0] if booking.guests else None
        if not guest:
            return {"error": "Nessun ospite"}
        pdf_bytes = generate_receipt(booking, guest, booking.property)
        url = upload_bytes(pdf_bytes, f"receipts/{booking_id}.pdf", "application/pdf")
        return {"ok": True, "url": url, "size": len(pdf_bytes)}
    except Exception as e:
        return {"error": str(e)}
    finally:
        db.close()


@app.get("/api/bookings/{booking_id}/receipt-download")
def download_receipt(booking_id: str):
    db = SessionLocal()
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
    finally:
        db.close()


@app.get("/health")
def health():
    return {"status": "ok"}


# IMPORTANTE: CORSMiddleware deve essere l'ULTIMO middleware aggiunto
# per essere il più esterno e intercettare anche le preflight
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://affittibrevi-frontend.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
