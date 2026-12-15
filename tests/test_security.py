import hashlib
import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("API_KEY_HASHES","reader:reader:"+hashlib.sha256(b"reader-test").hexdigest())
    return TestClient(app)

def test_missing_key(client):
    assert client.get("/documents").status_code==401

def test_invalid_key(client):
    assert client.get("/documents",headers={"Authorization":"Bearer wrong"}).status_code==401

def test_reader_cannot_upload(client):
    r=client.post("/documents",headers={"Authorization":"Bearer reader-test"},files={"file":("a.pdf",b"x")})
    assert r.status_code==403
