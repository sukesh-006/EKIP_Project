"""
Agent 1: Document Ingestion Agent
Responsibilities: parse uploaded PDF/DOCX/PPTX/XLSX (with OCR fallback for
scanned pages), persist the raw file to object storage, chunk the extracted
text, and hand chunks off to the Embedding Agent.
"""
import logging

from sqlalchemy.orm import Session

from app.agents.embedding_agent import embed_and_index_chunks
from app.db import models
from app.services import ingestion, storage

logger = logging.getLogger("ekip.agents.ingestion")


def run_ingestion(
    db: Session,
    org_id: str,
    user_id: str,
    filename: str,
    file_bytes: bytes,
    category: str | None = None,
) -> models.Document:
    file_type = ingestion.extract_file_type(filename)

    document = models.Document(
        org_id=org_id,
        uploaded_by=user_id,
        filename=filename,
        file_type=file_type,
        storage_path="",
        category=category,
        status="processing",
    )
    db.add(document)
    db.flush()  # assign document.id

    try:
        object_key = storage.upload_bytes(file_bytes, filename)
        document.storage_path = object_key

        pages = ingestion.extract_document_text(file_type, file_bytes)
        chunk_records: list[models.DocumentChunk] = []
        chunk_index = 0
        for page_number, page_text in pages:
            for chunk in ingestion.chunk_text(page_text):
                if not chunk.strip():
                    continue
                chunk_records.append(
                    models.DocumentChunk(
                        document_id=document.id,
                        chunk_index=chunk_index,
                        content=chunk,
                        token_count=len(chunk.split()),
                        page_number=page_number,
                    )
                )
                chunk_index += 1

        db.add_all(chunk_records)
        db.flush()

        embed_and_index_chunks(db, org_id=org_id, document_id=document.id, chunks=chunk_records)

        document.status = "indexed"
        db.commit()
        db.refresh(document)
        return document
    except Exception:
        logger.exception("Ingestion failed for document %s", filename)
        document.status = "failed"
        db.commit()
        raise
