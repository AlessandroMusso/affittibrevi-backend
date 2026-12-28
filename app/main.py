import os
from app.services.alloggiati_exporter import generate_file
from datetime import date, timedelta
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from uuid import uuid4
from app.api import precheckin, bookings, alloggiati, dashboard, identity
from app.database import Base, engine, SessionLocal
from app.models import Property, Booking, Guest, DocumentPhoto, IdentityVerification, Receipt, AuditLog
from app.models.property import Property as PropertyModel
from app.services.pdf_generator import generate_contract, generate_receipt
from app.services.storage import upload_bytes
from app.models.guest import Guest as GuestModel
from app.models.booking import Booking as BookingModel

app = FastAPI(title="Affitti Brevi API", version="0.1.0")

# Forza l'origine CORS nel codice
origins = ["https://affittibrevi-frontend.vercel.app"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def add_cors_on_errors(request: Request, call_next):
    try:
        response = await call_next(request)
    except Exception:
        response = JSONResponse({"error": "errore interno"}, status_code=500)
    origin = request.headers.get("origin")
    if origin and origin in origins:
        response.headers["Access-Control-Allow-Origin"] = origin
    return response

app.include_router(bookings.router)
app.include_router(precheckin.router)
app.include_router(alloggiati.router)
app.include_router(dashboard.router)
app.include_router(identity.router)

# Crea le tabelle all'avvio (a livello di modulo, non dentro un endpoint)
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

from fastapi.responses import StreamingResponse
from app.services.storage import download_bytes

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
