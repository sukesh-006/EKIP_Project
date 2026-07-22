"""
Auth + RBAC tests. Runs against in-memory SQLite (see conftest.py) — no
external services required.
"""


def _register_org(client):
    return client.post(
        "/api/auth/register-organization",
        json={
            "org_name": "Acme Corp",
            "industry": "Manufacturing",
            "admin_email": "admin@acme.example.com",
            "admin_full_name": "Ada Admin",
            "admin_password": "supersecret123",
        },
    )


def test_register_organization_creates_admin(app_client):
    resp = _register_org(app_client)
    assert resp.status_code == 201
    body = resp.json()
    assert body["user"]["role"] == "admin"
    assert "access_token" in body


def test_duplicate_registration_rejected(app_client):
    _register_org(app_client)
    resp = _register_org(app_client)
    assert resp.status_code == 409


def test_login_success_and_failure(app_client):
    _register_org(app_client)
    ok = app_client.post(
        "/api/auth/login",
        data={"username": "admin@acme.example.com", "password": "supersecret123"},
    )
    assert ok.status_code == 200

    bad = app_client.post(
        "/api/auth/login",
        data={"username": "admin@acme.example.com", "password": "wrongpassword"},
    )
    assert bad.status_code == 401


def test_employee_cannot_create_users(app_client):
    reg = _register_org(app_client)
    admin_token = reg.json()["access_token"]

    created = app_client.post(
        "/api/auth/users",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"email": "emp@acme.example.com", "full_name": "Eve Employee", "password": "password123", "role": "employee"},
    )
    assert created.status_code == 201

    login = app_client.post(
        "/api/auth/login", data={"username": "emp@acme.example.com", "password": "password123"}
    )
    employee_token = login.json()["access_token"]

    forbidden = app_client.post(
        "/api/auth/users",
        headers={"Authorization": f"Bearer {employee_token}"},
        json={"email": "x@acme.example.com", "full_name": "X", "password": "password123", "role": "employee"},
    )
    assert forbidden.status_code == 403


def test_me_requires_auth(app_client):
    resp = app_client.get("/api/auth/me")
    assert resp.status_code == 401
