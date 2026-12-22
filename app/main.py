import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from uuid import uuid4
from app.api import precheckin, bookings, alloggiati, dashboard, identity
from app.database import Base, engine, SessionLocal
from app.models import Property, Booking, Guest, DocumentPhoto, IdentityVerification, Receipt, AuditLog
from app.models.property import Property as PropertyModel

app = FastAPI(title="Affitti Brevi API", version="0.1.0")

# CORS: legge il dominio del frontend dalla variabile d'ambiente
frontend_url = os.getenv("FRONTEND_URL", "")
origins = [frontend_url] if frontend_url else []

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(bookings.router)
app.include_router(precheckin.router)
app.include_router(alloggiati.router)
app.include_router(dashboard.router)
app.include_router(identity.router)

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

Base.metadata.create_all(bind=engine)

@app.get("/health")
def health():
    return {"status": "ok"}
