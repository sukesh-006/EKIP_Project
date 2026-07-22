"""
Agent 4: Reasoning Agent
Responsibilities: multi-step reasoning over retrieved chunks and grounded
answer generation with inline citations back to source documents.
"""
from app.services import llm_client

SYSTEM_PROMPT = (
    "You are an enterprise knowledge assistant. Answer ONLY using the provided "
    "context excerpts. If the context does not contain the answer, say so plainly "
    "rather than guessing. Cite sources inline like [Source: <filename>]."
)


def reason(query: str, chunks: list[dict]) -> str:
    if not chunks:
        return (
            "I couldn't find anything in the knowledge base that answers this. "
            "This may indicate a documentation gap — it has been logged for review."
        )

    context = "\n\n".join(
        f"[Source: {c['filename']}]\n{c['content']}" for c in chunks
    )
    prompt = (
        f"Context excerpts:\n{context}\n\n"
        f"Question: {query}\n\n"
        "Give a clear, grounded answer. Reason step by step internally, but "
        "output only the final answer with inline [Source: filename] citations."
    )
    try:
        return llm_client.generate(prompt=prompt, system=SYSTEM_PROMPT, temperature=0.2, max_tokens=700)
    except llm_client.LLMError:
        # graceful degradation: no LLM configured/reachable — return the
        # raw top passages so the product still demonstrates retrieval quality
        top = chunks[0]
        return (
            "[LLM unavailable — showing the top matching passage instead]\n\n"
            f"From {top['filename']}:\n{top['content'][:600]}"
        )
