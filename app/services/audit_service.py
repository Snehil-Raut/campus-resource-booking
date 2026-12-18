from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.models.user import User


def create_auditlog_service(
    actor: User, action: str, targettype: str, targetid: int, db: Session
) -> None:

    audit_entry = AuditLog(
        actor_user_id=actor.id,
        action=action,
        target_type=targettype,
        target_id=targetid,
    )
    db.add(audit_entry)


def get_audit_logs_service(db: Session, limit: int = 10) -> list[AuditLog]:
    statement = select(AuditLog).order_by(desc(AuditLog.created_at)).limit(limit)
    results = db.execute(statement).scalars().all()
    return results
