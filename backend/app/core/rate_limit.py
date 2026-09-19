"""
API rate limiting via slowapi (Redis-backed in production, in-memory fallback).
When individual routes need rate limiting, decorate them with @limiter.limit("60/minute").
"""
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.core.config import get_settings

settings = get_settings()

storage_uri = settings.REDIS_URL if (settings.REDIS_URL and settings.REDIS_URL.strip()) else "memory://"

limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=storage_uri,
    default_limits=[settings.RATE_LIMIT_DEFAULT],
)
