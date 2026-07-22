"""
Agent 7: Knowledge Gap Agent
Responsibilities: identify missing SOPs/policies/documentation by mining
low-confidence retrieval events from real usage (see docs/04_research.md
for the rationale behind this "confidence-driven" approach).
"""
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db import models

settings = get_settings()


def flag_if_gap(db: Session, org_id: str, query_id: str, query_text: str, confidence: float) -> models.KnowledgeGap | None:
    """Called after retrieval; logs a gap if confidence is below threshold."""
    if confidence >= settings.RETRIEVAL_CONFIDENCE_THRESHOLD:
        return None

    gap = models.KnowledgeGap(
        org_id=org_id,
        topic=query_text[:500],
        query_id=query_id,
        description=(
            f"Retrieval confidence ({confidence:.2f}) fell below threshold "
            f"({settings.RETRIEVAL_CONFIDENCE_THRESHOLD}) for this query — the "
            "knowledge base may be missing coverage for this topic."
        ),
        status="open",
    )
    db.add(gap)
    db.flush()
    return gap


def list_top_gaps(db: Session, org_id: str, limit: int = 20) -> list[models.KnowledgeGap]:
    return (
        db.query(models.KnowledgeGap)
        .filter(models.KnowledgeGap.org_id == org_id, models.KnowledgeGap.status == "open")
        .order_by(models.KnowledgeGap.created_at.desc())
        .limit(limit)
        .all()
    )
