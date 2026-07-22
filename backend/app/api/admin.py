"""
Admin APIs: analytics dashboard data, agent execution traces, audit logs.
Admin-only (RBAC enforced).
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.agents.admin_agent import get_analytics_summary
from app.core.security import require_roles
from app.db import models
from app.db.base import get_db
from app.schemas.reports import AnalyticsSummary

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/analytics", response_model=AnalyticsSummary)
def analytics(db: Session = Depends(get_db), current_user: models.User = Depends(require_roles(["admin", "manager"]))):
    return get_analytics_summary(db, current_user.org_id)


@router.get("/agent-executions")
def agent_executions(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(["admin", "manager"])),
    limit: int = 50,
):
    rows = (
        db.query(models.AgentExecution)
        .join(models.Query, models.Query.id == models.AgentExecution.query_id)
        .filter(models.Query.org_id == current_user.org_id)
        .order_by(models.AgentExecution.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": r.id,
            "agent_name": r.agent_name,
            "status": r.status,
            "latency_ms": r.latency_ms,
            "created_at": r.created_at,
        }
        for r in rows
    ]


@router.get("/audit-logs")
def audit_logs(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(["admin"])),
    limit: int = 100,
):
    rows = (
        db.query(models.AuditLog)
        .filter(models.AuditLog.org_id == current_user.org_id)
        .order_by(models.AuditLog.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": r.id,
            "action": r.action,
            "method": r.method,
            "status_code": r.status_code,
            "ip_address": r.ip_address,
            "created_at": r.created_at,
        }
        for r in rows
    ]


@router.get("/users")
def list_users(db: Session = Depends(get_db), current_user: models.User = Depends(require_roles(["admin"]))):
    rows = db.query(models.User).filter(models.User.org_id == current_user.org_id).all()
    return [
        {"id": u.id, "email": u.email, "full_name": u.full_name, "role": u.role, "is_active": u.is_active}
        for u in rows
    ]
