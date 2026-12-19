def record_audit(db, **kwargs):
    from app.models.audit_log import AuditLog
    db.add(AuditLog(**kwargs))
