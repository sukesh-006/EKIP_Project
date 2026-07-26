"""
Shared pytest fixtures. Tests run against a temp-file-backed SQLite database
(not pure ':memory:') so that every session created during a test — including
the audit-log middleware's own SessionLocal(), which opens independently of
the request's DB dependency override — reads and writes the same physical
database. This covers auth, RBAC, ingestion-pipeline chunking logic, and
agent business logic that doesn't require the ML/vector stack. Full
integration tests against the real Docker Compose stack (Postgres/Qdrant/
Redis/MinIO) live in tests/test_integration.py and are skipped unless
RUN_INTEGRATION_TESTS=1 is set.

The rate limiter is configured with a memory:// URI so it never tries to
connect to a real Redis instance during unit tests.
"""
import os
import tempfile

_tmp_db_fd, _tmp_db_path = tempfile.mkstemp(suffix=".sqlite3")
os.close(_tmp_db_fd)
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp_db_path}"
os.environ.setdefault("JWT_SECRET", "test-secret")

# Point the rate limiter at an in-memory backend so no Redis connection is
# attempted.  This must happen *before* app.core.rate_limit (and therefore
# app.main) is imported.
os.environ["REDIS_URL"] = "memory://"

import pytest  # noqa: E402


@pytest.fixture()
def db_session():
    from app.db.base import Base, SessionLocal, engine
    from app.db import models  # noqa: F401 - register models on Base.metadata

    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def app_client(db_session):
    from fastapi.testclient import TestClient

    from app.db.base import get_db
    from app.main import app

    def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
