"""
Document APIs: upload (triggers Ingestion Agent), list, get, delete.
"""
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.agents.ingestion_agent import run_ingestion
from app.core.security import get_current_user, require_roles
from app.db import models
from app.db.base import get_db
from app.schemas.documents import DocumentOut, DocumentUploadResponse
from app.services import vector_store

router = APIRouter(prefix="/api/documents", tags=["documents"])

MAX_UPLOAD_BYTES = 25 * 1024 * 1024  # 25 MB


@router.post("/upload", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    category: str | None = Form(default=None),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(["admin", "manager"])),
):
    data = await file.read()
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds 25MB upload limit")
    if not data:
        raise HTTPException(status_code=400, detail="Empty file")

    try:
        document = run_ingestion(
            db,
            org_id=current_user.org_id,
            user_id=current_user.id,
            filename=file.filename,
            file_bytes=data,
            category=category,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    chunk_count = len(document.chunks)
    return DocumentUploadResponse(
        document=DocumentOut.model_validate(document),
        chunks_created=chunk_count,
        message=f"'{file.filename}' ingested and indexed successfully.",
    )


@router.get("", response_model=list[DocumentOut])
def list_documents(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return (
        db.query(models.Document)
        .filter(models.Document.org_id == current_user.org_id)
        .order_by(models.Document.created_at.desc())
        .all()
    )


@router.get("/{document_id}", response_model=DocumentOut)
def get_document(document_id: str, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    doc = (
        db.query(models.Document)
        .filter(models.Document.id == document_id, models.Document.org_id == current_user.org_id)
        .first()
    )
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(["admin", "manager"])),
):
    doc = (
        db.query(models.Document)
        .filter(models.Document.id == document_id, models.Document.org_id == current_user.org_id)
        .first()
    )
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    try:
        vector_store.delete_by_document(document_id)
    except Exception:  # noqa: BLE001 - best-effort vector cleanup
        pass

    db.delete(doc)
    db.commit()
