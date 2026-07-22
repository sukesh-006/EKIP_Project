"""
Agent 3: Retrieval Agent
Responsibilities: (optional) query expansion, vector search (Qdrant),
keyword search (Postgres full-text), merge + lightweight MMR-style rerank,
and confidence scoring.
"""
import logging

from sqlalchemy import text as sql_text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db import models
from app.services import embeddings, llm_client, vector_store

settings = get_settings()
logger = logging.getLogger("ekip.agents.retrieval")


def expand_query(query: str) -> list[str]:
    """Asks the LLM for 2 alternate phrasings to widen recall. Degrades
    gracefully (returns just the original query) if the LLM is unavailable —
    this keeps search usable even with no LLM configured."""
    try:
        raw = llm_client.generate(
            system="You rewrite search queries to widen recall for a document retrieval system.",
            prompt=(
                f"Original query: \"{query}\"\n"
                "Give exactly 2 alternate phrasings of this query, one per line, "
                "no numbering, no extra commentary."
            ),
            temperature=0.3,
            max_tokens=100,
        )
        alternates = [line.strip("- ").strip() for line in raw.splitlines() if line.strip()]
        return [query] + alternates[:2]
    except llm_client.LLMError:
        return [query]


def _keyword_search(db: Session, org_id: str, query: str, top_k: int) -> list[dict]:
    """Postgres full-text search fallback / complement to vector search."""
    rows = db.execute(
        sql_text(
            """
            SELECT dc.id AS chunk_id, dc.document_id,
                   ts_rank(to_tsvector('english', dc.content), plainto_tsquery('english', :q)) AS score
            FROM document_chunks dc
            JOIN documents d ON d.id = dc.document_id
            WHERE d.org_id = :org_id
              AND to_tsvector('english', dc.content) @@ plainto_tsquery('english', :q)
            ORDER BY score DESC
            LIMIT :top_k
            """
        ),
        {"q": query, "org_id": org_id, "top_k": top_k},
    ).fetchall()
    return [{"chunk_id": r.chunk_id, "document_id": r.document_id, "score": float(r.score)} for r in rows]


def retrieve(db: Session, org_id: str, query: str, top_k: int | None = None) -> tuple[list[dict], float, list[str]]:
    """Runs hybrid retrieval. Returns (ranked_chunks_with_metadata, confidence, expanded_queries)."""
    top_k = top_k or settings.RETRIEVAL_TOP_K
    expanded = expand_query(query)

    merged: dict[str, dict] = {}
    for q in expanded:
        try:
            vector = embeddings.embed_query(q)
            for hit in vector_store.search(vector=vector, org_id=org_id, top_k=top_k):
                cid = hit["chunk_id"]
                if cid not in merged or hit["score"] > merged[cid]["score"]:
                    merged[cid] = hit
        except Exception:  # noqa: BLE001 - vector search may be unavailable in dev
            logger.warning("Vector search unavailable, relying on keyword search only")

    try:
        for hit in _keyword_search(db, org_id, query, top_k):
            cid = hit["chunk_id"]
            # keyword scores (~0-1 ts_rank) are on a different scale; treat as tie-breaker only
            if cid not in merged:
                merged[cid] = {"chunk_id": cid, "document_id": hit["document_id"], "score": hit["score"] * 0.5}
    except Exception:  # noqa: BLE001 - keyword search requires Postgres tsvector support
        logger.warning("Keyword search failed (non-Postgres backend in tests?)")

    ranked = sorted(merged.values(), key=lambda h: h["score"], reverse=True)[:top_k]
    confidence = sum(h["score"] for h in ranked) / len(ranked) if ranked else 0.0

    # hydrate with chunk content + filename
    results = []
    if ranked:
        chunk_ids = [r["chunk_id"] for r in ranked]
        chunks = db.query(models.DocumentChunk).filter(models.DocumentChunk.id.in_(chunk_ids)).all()
        chunk_map = {c.id: c for c in chunks}
        doc_ids = {c.document_id for c in chunks}
        docs = db.query(models.Document).filter(models.Document.id.in_(doc_ids)).all()
        doc_map = {d.id: d for d in docs}
        for r in ranked:
            chunk = chunk_map.get(r["chunk_id"])
            if not chunk:
                continue
            doc = doc_map.get(chunk.document_id)
            results.append(
                {
                    "chunk_id": chunk.id,
                    "document_id": chunk.document_id,
                    "filename": doc.filename if doc else "unknown",
                    "content": chunk.content,
                    "score": round(float(r["score"]), 4),
                }
            )

    return results, round(confidence, 4), expanded
