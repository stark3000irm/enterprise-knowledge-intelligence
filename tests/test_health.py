from fastapi.testclient import TestClient
from app import main

client = TestClient(main.app)

def test_live():
    assert client.get("/health/live").json() == {"status": "ok"}

def test_ready(monkeypatch):
    monkeypatch.setattr(main, "check_database", lambda: None)
    assert client.get("/health/ready").json() == {"status": "ready"}

def test_unavailable(monkeypatch):
    def fail():
        raise RuntimeError("missing extension")
    monkeypatch.setattr(main, "check_database", fail)
    response = client.get("/health/ready")
    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}
