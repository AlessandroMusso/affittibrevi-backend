from datetime import datetime, timezone
from uuid import UUID
from sqlalchemy.orm import Session
from app.models.audit_log import AuditLog


def record_audit(
    db: Session,
    *,
    user_id: str | None = None,
    role: str | None = None,
    action: str,
    booking_id: UUID | None = None,
    result: str = "ok",
    details: dict | None = None,
) -> None:
    db.add(AuditLog(
        user_id=user_id,
        role=role,
        action=action,
        booking_id=booking_id,
        result=result,
        details=details or {},
    ))
