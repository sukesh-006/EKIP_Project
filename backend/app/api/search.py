"""
Search APIs: run the multi-agent RAG query pipeline; view query history.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.agents.graph import run_query_pipeline
from app.core.security import get_current_user
from app.db import models
from app.db.base import get_db
from app.schemas.search import AgentTraceItem, QueryHistoryItem, QueryRequest, QueryResponse, SourceChunk

router = APIRouter(prefix="/api/search", tags=["search"])


@router.post("/query", response_model=QueryResponse)
def query_knowledge_base(
    payload: QueryRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    query_row, final_state = run_query_pipeline(
        db,
        org_id=current_user.org_id,
        user_id=current_user.id,
        query_text=payload.query,
        top_k=payload.top_k,
    )

    sources = [SourceChunk(**c) for c in final_state.get("retrieved_chunks", [])]
    trace = [AgentTraceItem(**t) for t in final_state.get("trace", [])]

    return QueryResponse(
        query_id=query_row.id,
        answer=query_row.answer or "",
        confidence_score=query_row.confidence_score or 0.0,
        sources=sources,
        trace=trace,
    )


@router.get("/history", response_model=list[QueryHistoryItem])
def query_history(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
    limit: int = 25,
):
    return (
        db.query(models.Query)
        .filter(models.Query.org_id == current_user.org_id, models.Query.user_id == current_user.id)
        .order_by(models.Query.created_at.desc())
        .limit(limit)
        .all()
    )
