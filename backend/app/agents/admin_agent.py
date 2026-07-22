"""
Agent 10: Admin Intelligence Agent
Responsibilities: usage analytics, agent performance stats, and platform
health signals for the admin dashboard.
"""
from datetime import datetime, timedelta, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db import models


def get_analytics_summary(db: Session, org_id: str) -> dict:
    total_documents = db.query(models.Document).filter(models.Document.org_id == org_id).count()
    total_queries = db.query(models.Query).filter(models.Query.org_id == org_id).count()

    avg_confidence_row = (
        db.query(func.avg(models.Query.confidence_score))
        .filter(models.Query.org_id == org_id)
        .scalar()
    )
    avg_confidence = float(avg_confidence_row) if avg_confidence_row is not None else 0.0

    open_gaps = (
        db.query(models.KnowledgeGap)
        .filter(models.KnowledgeGap.org_id == org_id, models.KnowledgeGap.status == "open")
        .count()
    )
    open_contradictions = (
        db.query(models.Contradiction)
        .filter(models.Contradiction.org_id == org_id, models.Contradiction.status == "open")
        .count()
    )

    since = datetime.now(timezone.utc) - timedelta(days=7)
    recent = (
        db.query(models.Query)
        .filter(models.Query.org_id == org_id, models.Query.created_at >= since)
        .all()
    )
    by_day: dict[str, int] = {}
    for q in recent:
        day = q.created_at.strftime("%Y-%m-%d")
        by_day[day] = by_day.get(day, 0) + 1
    queries_last_7_days = [{"date": d, "count": c} for d, c in sorted(by_day.items())]

    latency_rows = (
        db.query(models.AgentExecution.agent_name, func.avg(models.AgentExecution.latency_ms))
        .join(models.Query, models.Query.id == models.AgentExecution.query_id)
        .filter(models.Query.org_id == org_id)
        .group_by(models.AgentExecution.agent_name)
        .all()
    )
    top_agent_latency_ms = {name: float(avg or 0) for name, avg in latency_rows}

    return {
        "total_documents": total_documents,
        "total_queries": total_queries,
        "avg_confidence": round(avg_confidence, 4),
        "open_knowledge_gaps": open_gaps,
        "open_contradictions": open_contradictions,
        "queries_last_7_days": queries_last_7_days,
        "top_agent_latency_ms": top_agent_latency_ms,
    }
