from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import require_admin
from app.db.session import get_db
from app.schemas.audit_log import AuditLogResponse
from app.services.audit_service import get_audit_logs_service

# API Router
router = APIRouter(tags=["Audit Logs"])


@router.get(
    "/audit-logs",
    response_model=list[AuditLogResponse],
    dependencies=[Depends(require_admin)],
)
def get_audit_logs(
    db: Session = Depends(get_db),
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
):
    return get_audit_logs_service(db, limit)
