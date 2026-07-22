"""
Object storage service backed by MinIO (S3-compatible).
Import of the `minio` SDK is lazy so the rest of the app can be imported
(and unit-tested) without MinIO installed/running.
"""
import io
import uuid
from datetime import timedelta

from app.core.config import get_settings

settings = get_settings()

_client = None


def _get_client():
    global _client
    if _client is None:
        from minio import Minio

        _client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE,
        )
        if not _client.bucket_exists(settings.MINIO_BUCKET):
            _client.make_bucket(settings.MINIO_BUCKET)
    return _client


def upload_bytes(data: bytes, filename: str, content_type: str = "application/octet-stream") -> str:
    """Uploads raw bytes and returns the object storage key."""
    client = _get_client()
    object_key = f"{uuid.uuid4()}-{filename}"
    client.put_object(
        settings.MINIO_BUCKET,
        object_key,
        data=io.BytesIO(data),
        length=len(data),
        content_type=content_type,
    )
    return object_key


def get_presigned_url(object_key: str, expires_minutes: int = 60) -> str:
    client = _get_client()
    return client.presigned_get_object(
        settings.MINIO_BUCKET, object_key, expires=timedelta(minutes=expires_minutes)
    )


def download_bytes(object_key: str) -> bytes:
    client = _get_client()
    response = client.get_object(settings.MINIO_BUCKET, object_key)
    try:
        return response.read()
    finally:
        response.close()
        response.release_conn()


def delete_object(object_key: str) -> None:
    client = _get_client()
    client.remove_object(settings.MINIO_BUCKET, object_key)
