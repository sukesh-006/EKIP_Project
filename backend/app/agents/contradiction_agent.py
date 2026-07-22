"""
Agent 6: Contradiction Detection Agent
Responsibilities: detect conflicting statements between two documents (or
between chunks pulled together at query time on the same topic) and persist
findings for governance review.
"""
import logging

from sqlalchemy.orm import Session

from app.db import models
from app.services import llm_client

logger = logging.getLogger("ekip.agents.contradiction")

SYSTEM_PROMPT = (
    "You are a policy compliance analyst. Compare the two excerpts and identify "
    "any factual or procedural contradictions between them. Respond with JSON: "
    '{"has_contradiction": bool, "description": str, "severity": "low"|"medium"|"high"}'
)


def _detect(excerpt_a: str, excerpt_b: str) -> dict:
    prompt = f"Excerpt A:\n{excerpt_a}\n\nExcerpt B:\n{excerpt_b}"
    try:
        return llm_client.generate_json(prompt=prompt, system=SYSTEM_PROMPT)
    except llm_client.LLMError:
        return {"has_contradiction": False, "description": "", "severity": "low"}


def check_documents_for_contradictions(db: Session, org_id: str, document_a_id: str, document_b_id: str) -> list[models.Contradiction]:
    chunks_a = db.query(models.DocumentChunk).filter(models.DocumentChunk.document_id == document_a_id).limit(10).all()
    chunks_b = db.query(models.DocumentChunk).filter(models.DocumentChunk.document_id == document_b_id).limit(10).all()

    findings: list[models.Contradiction] = []
    # Compare a bounded number of chunk pairs to keep LLM calls proportional,
    # rather than a full O(n*m) sweep — a lightweight heuristic (shared
    # keyword overlap) narrows candidate pairs first.
    candidate_pairs = _candidate_pairs(chunks_a, chunks_b, max_pairs=8)

    for chunk_a, chunk_b in candidate_pairs:
        result = _detect(chunk_a.content, chunk_b.content)
        if result.get("has_contradiction"):
            record = models.Contradiction(
                org_id=org_id,
                document_a_id=document_a_id,
                document_b_id=document_b_id,
                chunk_a_id=chunk_a.id,
                chunk_b_id=chunk_b.id,
                description=result.get("description", "Potential contradiction detected."),
                severity=result.get("severity", "medium"),
            )
            db.add(record)
            findings.append(record)

    db.flush()
    return findings


def _candidate_pairs(chunks_a: list[models.DocumentChunk], chunks_b: list[models.DocumentChunk], max_pairs: int) -> list[tuple]:
    def keywords(text: str) -> set[str]:
        return {w.lower() for w in text.split() if len(w) > 5}

    scored = []
    for a in chunks_a:
        kw_a = keywords(a.content)
        for b in chunks_b:
            overlap = len(kw_a & keywords(b.content))
            if overlap > 0:
                scored.append((overlap, a, b))
    scored.sort(key=lambda t: t[0], reverse=True)
    return [(a, b) for _, a, b in scored[:max_pairs]]


def check_chunk_set_for_contradictions(db: Session, org_id: str, chunks: list[dict]) -> list[dict]:
    """Opportunistic check triggered from the query pipeline when retrieved
    chunks span more than one document on the same topic (see graph.py)."""
    by_doc: dict[str, list[dict]] = {}
    for c in chunks:
        by_doc.setdefault(c["document_id"], []).append(c)

    if len(by_doc) < 2:
        return []

    doc_ids = list(by_doc.keys())[:2]
    a_chunk = by_doc[doc_ids[0]][0]
    b_chunk = by_doc[doc_ids[1]][0]
    result = _detect(a_chunk["content"], b_chunk["content"])
    if not result.get("has_contradiction"):
        return []

    record = models.Contradiction(
        org_id=org_id,
        document_a_id=a_chunk["document_id"],
        document_b_id=b_chunk["document_id"],
        chunk_a_id=a_chunk["chunk_id"],
        chunk_b_id=b_chunk["chunk_id"],
        description=result.get("description", "Potential contradiction detected."),
        severity=result.get("severity", "medium"),
    )
    db.add(record)
    db.flush()
    return [result]
