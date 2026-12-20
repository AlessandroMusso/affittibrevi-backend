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

Base.metadata.create_all(bind=engine)

@app.get("/health")
def health():
    return {"status": "ok"}
