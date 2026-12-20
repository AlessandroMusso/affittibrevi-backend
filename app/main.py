from fastapi import FastAPI
from app.api import precheckin, bookings, alloggiati, dashboard, identity
from app.database import Base, engine
from app.models import Property, Booking, Guest, DocumentPhoto, IdentityVerification, Receipt, AuditLog

app = FastAPI(title="Affitti Brevi API", version="0.1.0")
app.include_router(bookings.router)
app.include_router(precheckin.router)
app.include_router(alloggiati.router)
app.include_router(dashboard.router)
app.include_router(identity.router)
from pydantic import BaseModel
from uuid import uuid4
from app.models.property import Property
from app.database import SessionLocal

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
    prop = Property(id=uuid4(), name=p.name, address=p.address, city=p.city, region=p.region, cin=p.cin, max_guests=p.max_guests)
    db.add(prop)
    db.commit()
    db.refresh(prop)
    db.close()
    return {"id": str(prop.id), "name": prop.name}
Base.metadata.create_all(bind=engine)

@app.get("/health")
def health():
    return {"status": "ok"}
