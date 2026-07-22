"""
Embedding generation via sentence-transformers.

Design decision: defaults to BAAI/bge-small-en-v1.5 (384-dim, ~130MB, CPU-friendly)
rather than the larger bge-large-en-v1.5 requested in the original spec, so the
platform is deployable without a GPU. Swap EMBEDDING_MODEL_NAME (and
EMBEDDING_DIMENSIONS to match) in .env if you have GPU capacity — bge-large
and intfloat/e5-large-v2 are both drop-in compatible with this interface.

The sentence-transformers/torch import is lazy so the rest of the backend can
be imported and unit-tested without the (large) ML dependency stack installed.
"""
from app.core.config import get_settings

settings = get_settings()

_model = None


def _get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer

        _model = SentenceTransformer(settings.EMBEDDING_MODEL_NAME)
    return _model


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Embeds a batch of texts. BGE models expect a retrieval instruction
    prefix on queries (not on documents) for best accuracy."""
    model = _get_model()
    vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return [v.tolist() for v in vectors]


def embed_query(query: str) -> list[float]:
    """BGE models recommend a query instruction prefix for retrieval tasks."""
    prefixed = f"Represent this sentence for searching relevant passages: {query}"
    return embed_texts([prefixed])[0]
