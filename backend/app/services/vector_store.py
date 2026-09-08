"""
Vector store service backed by Qdrant.
Lazy client import so the module can be imported without qdrant-client
installed (useful for fast unit tests of unrelated modules).
"""
import uuid

from app.core.config import get_settings

settings = get_settings()

_client = None


def _get_client():
    global _client
    if _client is None:
        from qdrant_client import QdrantClient

        _client = QdrantClient(url=settings.QDRANT_URL, api_key=settings.QDRANT_API_KEY or None)
        _ensure_collection(_client)
    return _client


def _ensure_collection(client) -> None:
    from qdrant_client.models import Distance, VectorParams

    existing = [c.name for c in client.get_collections().collections]
    if settings.QDRANT_COLLECTION not in existing:
        client.create_collection(
            collection_name=settings.QDRANT_COLLECTION,
            vectors_config=VectorParams(size=settings.EMBEDDING_DIMENSIONS, distance=Distance.COSINE),
        )


def upsert_chunk_vector(vector: list[float], chunk_id: str, document_id: str, org_id: str, content_preview: str) -> str:
    """Stores a single chunk embedding in Qdrant. Returns the Qdrant point id."""
    from qdrant_client.models import PointStruct

    client = _get_client()
    point_id = str(uuid.uuid4())
    client.upsert(
        collection_name=settings.QDRANT_COLLECTION,
        points=[
            PointStruct(
                id=point_id,
                vector=vector,
                payload={
                    "chunk_id": chunk_id,
                    "document_id": document_id,
                    "org_id": org_id,
                    "preview": content_preview[:300],
                },
            )
        ],
    )
    return point_id


def search(vector: list[float], org_id: str, top_k: int = 6) -> list[dict]:
    """Semantic search scoped to an organization. Returns list of {chunk_id, document_id, score}."""
    from qdrant_client.models import FieldCondition, Filter, MatchValue

    client = _get_client()
    results = client.search(
        collection_name=settings.QDRANT_COLLECTION,
        query_vector=vector,
        query_filter=Filter(must=[FieldCondition(key="org_id", match=MatchValue(value=org_id))]),
        limit=top_k,
    )
    return [
        {
            "chunk_id": r.payload.get("chunk_id"),
            "document_id": r.payload.get("document_id"),
            "score": r.score,
        }
        for r in results
    ]


def delete_by_document(document_id: str) -> None:
    from qdrant_client.models import FieldCondition, Filter, MatchValue

    client = _get_client()
    client.delete(
        collection_name=settings.QDRANT_COLLECTION,
        points_selector=Filter(must=[FieldCondition(key="document_id", match=MatchValue(value=document_id))]),
    )
