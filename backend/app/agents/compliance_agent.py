"""
Agent 8: Compliance Agent
Responsibilities: check a policy document against a reference regulation/
standard document and produce structured findings.
"""
from sqlalchemy.orm import Session

from app.db import models
from app.services import llm_client

SYSTEM_PROMPT = (
    "You are a compliance auditor. Compare the POLICY document against the "
    "REGULATION document. Identify clauses in the policy that are missing, "
    "weaker than, or conflicting with the regulation. Respond with JSON: "
    '{"findings": [{"clause": str, "issue": str, "severity": "low"|"medium"|"high", '
    '"recommendation": str}], "overall_status": "compliant"|"partially_compliant"|"non_compliant"}'
)


def _document_text(db: Session, document_id: str, max_chars: int = 6000) -> str:
    chunks = (
        db.query(models.DocumentChunk)
        .filter(models.DocumentChunk.document_id == document_id)
        .order_by(models.DocumentChunk.chunk_index)
        .all()
    )
    return "\n".join(c.content for c in chunks)[:max_chars]


def check_compliance(db: Session, policy_document_id: str, regulation_document_id: str) -> dict:
    policy_text = _document_text(db, policy_document_id)
    regulation_text = _document_text(db, regulation_document_id)

    prompt = f"POLICY document:\n{policy_text}\n\nREGULATION document:\n{regulation_text}"
    try:
        result = llm_client.generate_json(prompt=prompt, system=SYSTEM_PROMPT, max_tokens=1200)
    except llm_client.LLMError:
        result = {
            "findings": [],
            "overall_status": "unknown",
        }
    result.setdefault("findings", [])
    result.setdefault("overall_status", "unknown")
    return result
