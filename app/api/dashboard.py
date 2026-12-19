from fastapi import APIRouter

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

@router.get("/alloggiati-status")
def status():
    return {"summary": {"submitted": 0, "pending": 0, "failed": 0}, "items": [], "total": 0}
