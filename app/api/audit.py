from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.audit_log import AuditLog
from app.services.auth import require_role

router = APIRouter(prefix="/api/audit-logs", tags=["audit"])


@router.get("")
def list_audit_logs(
    action: str | None = Query(None),
    booking_id: str | None = Query(None),
    limit: int = Query(50, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    user: dict = Depends(require_role("host")),
):
    q = db.query(AuditLog)
    if action:
        q = q.filter(AuditLog.action == action)
    if booking_id:
        q = q.filter(AuditLog.booking_id == booking_id)
    total = q.count()
    logs = q.order_by(AuditLog.timestamp.desc()).offset(offset).limit(limit).all()
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": [
            {
                "id": str(l.id),
                "timestamp": l.timestamp.isoformat(),
                "user_id": l.user_id,
                "role": l.role,
                "action": l.action,
                "booking_id": str(l.booking_id) if l.booking_id else None,
                "result": l.result,
                "details": l.details,
            }
            for l in logs
        ],
    }
