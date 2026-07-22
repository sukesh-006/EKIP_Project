"""
Agent 2: Embedding Agent
Responsibilities: clean/normalize chunk text, generate embeddings in batch,
and index them into Qdrant + record metadata in Postgres.
"""
import re

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db import models
from app.services import embeddings, vector_store

settings = get_settings()


def _clean(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    return text


def embed_and_index_chunks(db: Session, org_id: str, document_id: str, chunks: list[models.DocumentChunk]) -> None:
    if not chunks:
        return

    cleaned = [_clean(c.content) for c in chunks]
    vectors = embeddings.embed_texts(cleaned)

    embedding_records = []
    for chunk, vector in zip(chunks, vectors):
        point_id = vector_store.upsert_chunk_vector(
            vector=vector,
            chunk_id=chunk.id,
            document_id=document_id,
            org_id=org_id,
            content_preview=chunk.content,
        )
        embedding_records.append(
            models.Embedding(
                chunk_id=chunk.id,
                vector_id=point_id,
                model_name=settings.EMBEDDING_MODEL_NAME,
                dimensions=settings.EMBEDDING_DIMENSIONS,
            )
        )
    db.add_all(embedding_records)
    db.flush()
