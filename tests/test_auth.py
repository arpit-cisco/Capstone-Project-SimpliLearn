import logging
from datetime import UTC, datetime, timedelta
from io import StringIO
from secrets import token_urlsafe

import jwt
import pytest

from app.config import JWT_ALGORITHM, JWT_ISSUER, JWT_SECRET_KEY
from app.db.database import session_scope
from app.repositories.user_repository import find_user_by_username


def sign_in(client, passwords, role):
    response = client.post("/auth/login", json={"username": role, "password": passwords[role]})
    assert response.status_code == 200
    assert response.headers["Cache-Control"] == "no-store"
    assert response.json()["token_type"] == "bearer"
    return response.json()["access_token"]


def headers(token):
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.parametrize("role", ["admin", "viewer"])
def test_login_and_safe_profile(anonymous_client, account_passwords, role):
    token = sign_in(anonymous_client, account_passwords, role)
    response = anonymous_client.get("/auth/me", headers=headers(token))
    assert response.status_code == 200
    data = response.json()
    assert set(data) == {"username", "role", "is_active", "created_at"}
    assert data["username"] == data["role"] == role
    assert data["is_active"] and data["created_at"].endswith("Z")


def test_wrong_and_unknown_credentials_are_indistinguishable(anonymous_client, account_passwords):
    results = [
        anonymous_client.post("/auth/login", json={"username": user, "password": token_urlsafe(24)})
        for user in ("admin", "nonexistent")
    ]
    assert all(response.status_code == 401 and response.headers["WWW-Authenticate"] == "Bearer"
               for response in results)
    assert results[0].json() == results[1].json()


def test_missing_token_for_all_data_routes(anonymous_client, device_json):
    assert anonymous_client.get("/health").status_code == 200
    assert anonymous_client.get("/docs").status_code == 200
    for path in ("/devices", "/devices/summary", "/devices/RTR-101", "/devices/RTR-101/probe",
                 "/alerts", "/analytics/devices", "/auth/me"):
        response = anonymous_client.get(path)
        assert response.status_code == 401
        assert response.headers["WWW-Authenticate"] == "Bearer"
    assert anonymous_client.post("/devices", json=device_json).status_code == 401
    assert anonymous_client.patch("/devices/RTR-101/status", json={"status": "offline"}).status_code == 401


@pytest.mark.parametrize("kind", ["malformed", "expired", "tampered", "missing_claim", "other_algorithm"])
def test_invalid_token(anonymous_client, account_passwords, factory, kind):
    with session_scope(factory) as session:
        user_id = find_user_by_username(session, "admin").id
    now = datetime.now(UTC)
    claims = {"sub": user_id, "iat": now - timedelta(hours=1), "exp": now + timedelta(minutes=1), "iss": JWT_ISSUER}
    if kind == "malformed":
        token = "invalid"
    elif kind == "other_algorithm":
        token = jwt.encode(claims, token_urlsafe(64), algorithm="HS384")
    else:
        if kind == "expired":
            claims["exp"] = now - timedelta(seconds=1)
        if kind == "missing_claim":
            del claims["iat"]
        token = jwt.encode(claims, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
        if kind == "tampered":
            body, signature = token.rsplit(".", 1)
            token = body + "." + ("A" if signature[0] != "A" else "B") + signature[1:]
    result = anonymous_client.get("/auth/me", headers=headers(token))
    assert result.status_code == 401
    assert result.headers["WWW-Authenticate"] == "Bearer"


@pytest.mark.parametrize("change", ["disable", "delete", "change_role", "invalid_hash"])
def test_account_state_is_checked(anonymous_client, account_passwords, factory, device_json, change):
    token = sign_in(anonymous_client, account_passwords, "admin")
    with session_scope(factory, write=True) as session:
        account = find_user_by_username(session, "admin")
        if change == "disable":
            account.is_active = False
        elif change == "delete":
            session.delete(account)
        elif change == "invalid_hash":
            account.hashed_password = "$argon2id$malformed"
        else:
            account.role = "viewer"
    if change == "invalid_hash":
        response = anonymous_client.post("/auth/login", json={"username": "admin", "password": account_passwords["admin"]})
        assert response.status_code == 401
    elif change == "change_role":
        assert anonymous_client.get("/auth/me", headers=headers(token)).json()["role"] == "viewer"
        assert anonymous_client.post("/devices", headers=headers(token), json=device_json).status_code == 403
    else:
        assert anonymous_client.get("/auth/me", headers=headers(token)).status_code == 401
        response = anonymous_client.post("/auth/login", json={"username": "admin", "password": account_passwords["admin"]})
        assert response.status_code == 401


def test_viewer_reads_admin_writes_and_probe_is_read_only(anonymous_client, account_passwords, device_json):
    admin = headers(sign_in(anonymous_client, account_passwords, "admin"))
    viewer = headers(sign_in(anonymous_client, account_passwords, "viewer"))
    api = anonymous_client
    assert api.post("/devices", headers=viewer, json=device_json).status_code == 403
    assert api.post("/devices", headers=admin, json=device_json).status_code == 201
    assert api.patch("/devices/RTR-101/status", headers=viewer, json={"status": "offline"}).status_code == 403
    for path in ("/devices", "/devices/summary", "/analytics/devices", "/alerts"):
        assert api.get(path, headers=viewer).status_code == 200
    assert api.get("/devices/RTR-101/probe", headers=viewer).json()["simulated"]
    assert api.get("/devices/RTR-101", headers=viewer).json()["status"] == "online"
    assert api.get("/alerts", headers=viewer).json() == []
    assert api.patch("/devices/RTR-101/status", headers=admin, json={"status": "offline"}).status_code == 200
    assert len(api.get("/alerts", headers=viewer).json()) == 1


def test_validation_and_logs_do_not_echo_credentials(anonymous_client, monkeypatch):
    output = StringIO()
    monkeypatch.setattr(logging.getLogger("netpulse").handlers[0], "stream", output)
    secret = token_urlsafe(24)
    response = anonymous_client.post("/auth/login", json={"username": " ", "password": {"data": secret}})
    assert response.status_code == 422
    assert secret not in response.text
    assert secret not in output.getvalue()
    assert "request_completed" in output.getvalue()
    assert all(set(item) == {"loc", "msg", "type"} for item in response.json()["detail"])


def test_invalid_device_identifier_is_rejected(client, device_json):
    device_json["device_id"] = "contains spaces"
    assert client.post("/devices", json=device_json).status_code == 422
    assert client.get("/devices").json() == []


@pytest.mark.parametrize("origin", ["http://localhost:5173", "http://127.0.0.1:5173"])
def test_cors_accepts_only_configured_origins(anonymous_client, origin):
    request = {
        "Origin": origin, "Access-Control-Request-Method": "PATCH",
        "Access-Control-Request-Headers": "authorization,content-type,x-request-id",
    }
    allowed = anonymous_client.options("/devices/RTR-101/status", headers=request)
    assert allowed.status_code == 200
    assert allowed.headers["Access-Control-Allow-Origin"] == origin
    assert "DELETE" not in allowed.headers["Access-Control-Allow-Methods"]
    assert "X-Request-ID" in allowed.headers
    request["Origin"] = "http://unrelated.example"
    denied = anonymous_client.options("/devices/RTR-101/status", headers=request)
    assert denied.status_code == 400
    assert "Access-Control-Allow-Origin" not in denied.headers


def test_security_headers_on_success_and_error(anonymous_client):
    for path in ("/health", "/devices"):
        response = anonymous_client.get(path)
        assert response.headers["X-Content-Type-Options"] == "nosniff"
        assert response.headers["X-Frame-Options"] == "DENY"
        assert response.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"
