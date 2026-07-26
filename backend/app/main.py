"""
EKIP backend entrypoint.
"""
import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from redis.exceptions import ConnectionError as RedisConnectionError
from starlette.responses import Response
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.api import admin, ai, auth, documents, reports, search
from app.core.config import get_settings
from app.core.rate_limit import limiter
from app.db.base import Base, engine
from app.middleware.audit_log import AuditLogMiddleware

logging.basicConfig(level=logging.INFO)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # In production, run `alembic upgrade head` instead of create_all.
    # create_all is kept here as a zero-config convenience for local/dev use.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title=settings.APP_NAME, version="1.0.0", lifespan=lifespan)

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.CORS_ORIGINS.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Rate limiting ---
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return Response(content='{"detail":"Rate limit exceeded"}', status_code=429, media_type="application/json")


@app.exception_handler(RedisConnectionError)
async def redis_connection_error_handler(request: Request, exc: RedisConnectionError):
    """Catch Redis ConnectionError before it bubbles into the rate-limit handler."""
    logging.getLogger(__name__).warning("Redis unavailable: %s", exc)
    return Response(
        content='{"detail":"Service temporarily unavailable"}',
        status_code=503,
        media_type="application/json",
    )


# --- Audit logging ---
app.add_middleware(AuditLogMiddleware)

# --- Prometheus metrics ---
REQUEST_COUNT = Counter("ekip_http_requests_total", "Total HTTP requests", ["method", "path", "status"])
REQUEST_LATENCY = Histogram("ekip_http_request_latency_seconds", "Request latency", ["method", "path"])


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    duration = time.perf_counter() - start
    path = request.url.path
    REQUEST_COUNT.labels(request.method, path, response.status_code).inc()
    REQUEST_LATENCY.labels(request.method, path).observe(duration)
    return response


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.APP_NAME}


# --- Routers ---
app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(search.router)
app.include_router(ai.router)
app.include_router(reports.router)
app.include_router(admin.router)
