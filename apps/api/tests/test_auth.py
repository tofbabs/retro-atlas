from __future__ import annotations

import jwt
import pytest
from app.config import settings
from app.main import app
from fastapi.testclient import TestClient


@pytest.fixture
def client() -> TestClient:
    with TestClient(app) as c:
        yield c


@pytest.mark.unit
def test_me_anonymous_when_auth_disabled(monkeypatch, client) -> None:
    monkeypatch.setattr(settings, "supabase_jwt_secret", None)
    resp = client.get("/me")
    assert resp.status_code == 200
    body = resp.json()
    assert body == {"authenticated": False, "auth_enabled": False, "user": None}


@pytest.mark.unit
def test_me_reads_valid_token(monkeypatch, client) -> None:
    secret = "test-secret-key-01234567890123456789"
    monkeypatch.setattr(settings, "supabase_jwt_secret", secret)
    token = jwt.encode(
        {"sub": "user-123", "email": "a@b.com", "role": "authenticated", "aud": "authenticated"},
        secret,
        algorithm="HS256",
    )
    resp = client.get("/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["authenticated"] is True
    assert body["user"]["id"] == "user-123"
    assert body["user"]["email"] == "a@b.com"


@pytest.mark.unit
def test_invalid_token_rejected(monkeypatch, client) -> None:
    monkeypatch.setattr(settings, "supabase_jwt_secret", "test-secret-key-01234567890123456789")
    resp = client.get("/me", headers={"Authorization": "Bearer not-a-jwt"})
    assert resp.status_code == 401


@pytest.mark.unit
def test_token_signed_with_wrong_secret_rejected(monkeypatch, client) -> None:
    monkeypatch.setattr(settings, "supabase_jwt_secret", "server-secret-key-0123456789012345")
    forged = jwt.encode(
        {"sub": "attacker", "aud": "authenticated"},
        "attacker-secret-key-012345678901234",
        algorithm="HS256",
    )
    resp = client.get("/me", headers={"Authorization": f"Bearer {forged}"})
    assert resp.status_code == 401
