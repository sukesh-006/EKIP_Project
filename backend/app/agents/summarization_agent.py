"""
Agent 5: Summarization Agent
Responsibilities: executive / department / compliance summaries of a document.

Design decision: uses the same pluggable LLM client (with a tuned prompt per
summary type) rather than bundling facebook/bart-large-cnn as a second,
separately-loaded model — one model-loading path is simpler to operate and
the LLM already needs to be available for the reasoning agent. To use a
dedicated local summarizer instead, swap this function's body for a
`transformers.pipeline("summarization", model="facebook/bart-large-cnn")`
call — the call signature (list[str] chunks -> str summary) stays the same.
"""
from sqlalchemy.orm import Session

from app.db import models
from app.services import llm_client

_PROMPTS = {
    "executive": "Write a concise executive summary (5-7 sentences) highlighting business-critical points.",
    "department": "Write a department-level operational summary focused on actionable process details.",
    "compliance": "Write a compliance-focused summary highlighting obligations, deadlines, and risk areas.",
}


def summarize_document(db: Session, document_id: str, summary_type: str = "executive") -> str:
    chunks = (
        db.query(models.DocumentChunk)
        .filter(models.DocumentChunk.document_id == document_id)
        .order_by(models.DocumentChunk.chunk_index)
        .all()
    )
    if not chunks:
        return "No content available to summarize."

    # cap input size for the LLM context window
    full_text = "\n".join(c.content for c in chunks)[:12000]
    instruction = _PROMPTS.get(summary_type, _PROMPTS["executive"])

    try:
        return llm_client.generate(
            system="You are a precise enterprise document summarizer.",
            prompt=f"{instruction}\n\nDocument content:\n{full_text}",
            temperature=0.2,
            max_tokens=500,
        )
    except llm_client.LLMError:
        # graceful fallback: naive extractive summary (first + longest chunks)
        preview = " ".join(c.content for c in chunks[:3])[:800]
        return f"[LLM unavailable — extractive preview]\n{preview}"
