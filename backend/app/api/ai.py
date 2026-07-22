"""
AI APIs: on-demand summarization, contradiction checks, compliance checks,
and knowledge-gap listing.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.agents import compliance_agent, contradiction_agent, knowledge_gap_agent, summarization_agent
from app.core.security import get_current_user, require_roles
from app.db import models
from app.db.base import get_db
from app.schemas.ai import (
    ComplianceCheckRequest,
    ComplianceCheckResponse,
    ContradictionCheckRequest,
    ContradictionOut,
    KnowledgeGapOut,
    SummarizeRequest,
    SummarizeResponse,
)

router = APIRouter(prefix="/api/ai", tags=["ai"])


@router.post("/summarize", response_model=SummarizeResponse)
def summarize(
    payload: SummarizeRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    summary = summarization_agent.summarize_document(db, payload.document_id, payload.summary_type)
    return SummarizeResponse(document_id=payload.document_id, summary_type=payload.summary_type, summary=summary)


@router.post("/contradictions/check", response_model=list[ContradictionOut])
def check_contradictions(
    payload: ContradictionCheckRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(["admin", "manager"])),
):
    findings = contradiction_agent.check_documents_for_contradictions(
        db, org_id=current_user.org_id, document_a_id=payload.document_a_id, document_b_id=payload.document_b_id
    )
    db.commit()
    return findings


@router.get("/contradictions", response_model=list[ContradictionOut])
def list_contradictions(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return (
        db.query(models.Contradiction)
        .filter(models.Contradiction.org_id == current_user.org_id)
        .order_by(models.Contradiction.created_at.desc())
        .all()
    )


@router.post("/compliance/check", response_model=ComplianceCheckResponse)
def check_compliance(
    payload: ComplianceCheckRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(["admin", "manager"])),
):
    result = compliance_agent.check_compliance(db, payload.policy_document_id, payload.regulation_document_id)
    return ComplianceCheckResponse(
        policy_document_id=payload.policy_document_id,
        regulation_document_id=payload.regulation_document_id,
        findings=result.get("findings", []),
        overall_status=result.get("overall_status", "unknown"),
    )


@router.get("/knowledge-gaps", response_model=list[KnowledgeGapOut])
def list_knowledge_gaps(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return knowledge_gap_agent.list_top_gaps(db, current_user.org_id)
