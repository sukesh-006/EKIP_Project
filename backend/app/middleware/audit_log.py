"""
Middleware that records every API call to the audit_logs table.
User identity is decoded best-effort from the JWT if present; unauthenticated
calls (e.g. /auth/login) are still logged with user_id=None.
"""
import logging

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from app.core.config import get_settings
from app.core.security import decode_token
from app.db.base import SessionLocal
from app.db import models

settings = get_settings()
logger = logging.getLogger("ekip.audit")

# Endpoints we don't need to spam the audit log with
_SKIP_PREFIXES = ("/docs", "/openapi.json", "/health", "/metrics", "/favicon.ico")


class AuditLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        if request.method == "OPTIONS" or path.startswith(_SKIP_PREFIXES):
            return await call_next(request)

        response = await call_next(request)

        user_id = None
        org_id = None
        auth_header = request.headers.get("authorization", "")
        if auth_header.lower().startswith("bearer "):
            try:
                payload = decode_token(auth_header.split(" ", 1)[1])
                user_id = payload.get("sub")
                org_id = payload.get("org_id")
            except Exception:  # noqa: BLE001 - audit logging must never break the request
                pass

        try:
            db = SessionLocal()
            db.add(
                models.AuditLog(
                    org_id=org_id,
                    user_id=user_id,
                    action=f"{request.method} {path}",
                    endpoint=path,
                    method=request.method,
                    status_code=response.status_code,
                    ip_address=request.client.host if request.client else None,
                )
            )
            db.commit()
            db.close()
        except Exception:  # noqa: BLE001
            logger.exception("Failed to write audit log")

        return response
