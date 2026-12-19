from fastapi import FastAPI
from app.api import precheckin, bookings, alloggiati, dashboard, identity

app = FastAPI(title="Affitti Brevi API", version="0.1.0")
app.include_router(bookings.router)
app.include_router(precheckin.router)
app.include_router(alloggiati.router)
app.include_router(dashboard.router)
app.include_router(identity.router)

@app.get("/health")
def health():
    return {"status": "ok"}
