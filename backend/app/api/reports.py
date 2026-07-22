"""
Report APIs: generate a PDF report, list reports, download a report.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.agents.report_agent import generate_report
from app.core.security import get_current_user, require_roles
from app.db import models
from app.db.base import get_db
from app.schemas.reports import ReportGenerateRequest, ReportOut
from app.services import storage

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.post("/generate", response_model=ReportOut)
def create_report(
    payload: ReportGenerateRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(["admin", "manager"])),
):
    report = generate_report(
        db,
        org_id=current_user.org_id,
        user_id=current_user.id,
        report_type=payload.report_type,
        title=payload.title,
    )
    db.commit()
    return report


@router.get("", response_model=list[ReportOut])
def list_reports(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return (
        db.query(models.Report)
        .filter(models.Report.org_id == current_user.org_id)
        .order_by(models.Report.created_at.desc())
        .all()
    )


@router.get("/{report_id}/download")
def download_report(report_id: str, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    report = (
        db.query(models.Report)
        .filter(models.Report.id == report_id, models.Report.org_id == current_user.org_id)
        .first()
    )
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    url = storage.get_presigned_url(report.storage_path)
    return {"url": url}
