"""
Agent 9: Report Generation Agent
Responsibilities: compile analytics + agent findings into a PDF report,
store it in object storage, and persist a Report record.
"""
import io
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.agents import admin_agent
from app.db import models
from app.services import storage


def _build_pdf(title: str, sections: list[tuple[str, str]]) -> bytes:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter, topMargin=0.8 * inch, bottomMargin=0.8 * inch)
    styles = getSampleStyleSheet()
    story = [Paragraph(title, styles["Title"]), Spacer(1, 0.2 * inch)]
    story.append(Paragraph(f"Generated: {datetime.now(timezone.utc).isoformat()}", styles["Normal"]))
    story.append(Spacer(1, 0.3 * inch))

    for heading, body in sections:
        story.append(Paragraph(heading, styles["Heading2"]))
        story.append(Paragraph(body.replace("\n", "<br/>"), styles["Normal"]))
        story.append(Spacer(1, 0.25 * inch))

    doc.build(story)
    return buf.getvalue()


def generate_report(db: Session, org_id: str, user_id: str, report_type: str, title: str | None = None) -> models.Report:
    summary = admin_agent.get_analytics_summary(db, org_id)
    gaps = (
        db.query(models.KnowledgeGap)
        .filter(models.KnowledgeGap.org_id == org_id, models.KnowledgeGap.status == "open")
        .limit(10)
        .all()
    )
    contradictions = (
        db.query(models.Contradiction)
        .filter(models.Contradiction.org_id == org_id, models.Contradiction.status == "open")
        .limit(10)
        .all()
    )

    report_title = title or f"{report_type.title()} Report"
    sections = [
        (
            "Knowledge Base Overview",
            f"Total documents: {summary['total_documents']}\n"
            f"Total queries answered: {summary['total_queries']}\n"
            f"Average retrieval confidence: {summary['avg_confidence']:.2f}",
        ),
        (
            "Open Knowledge Gaps",
            "\n".join(f"- {g.topic}" for g in gaps) or "No open knowledge gaps.",
        ),
        (
            "Open Contradictions",
            "\n".join(f"- {c.description} (severity: {c.severity})" for c in contradictions)
            or "No open contradictions.",
        ),
    ]

    pdf_bytes = _build_pdf(report_title, sections)
    object_key = storage.upload_bytes(pdf_bytes, f"{report_type}_report.pdf", content_type="application/pdf")

    report = models.Report(
        org_id=org_id,
        generated_by=user_id,
        report_type=report_type,
        title=report_title,
        storage_path=object_key,
    )
    db.add(report)
    db.flush()
    return report
