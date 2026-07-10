import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.mark.unit
def test_health() -> None:
    with TestClient(app) as client:
        resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


@pytest.mark.unit
def test_root() -> None:
    with TestClient(app) as client:
        resp = client.get("/")
    assert resp.status_code == 200
    data = resp.json()
    assert data["service"] == "retro-atlas-api"
