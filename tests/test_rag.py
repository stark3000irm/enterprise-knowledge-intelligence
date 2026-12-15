from uuid import uuid4
from fastapi.testclient import TestClient
from app.main import app
from app import rag
from app.security import principal, Principal
import pytest

@pytest.fixture(autouse=True)
def auth():
    app.dependency_overrides[principal]=lambda: Principal('test','editor')
    yield
    app.dependency_overrides.pop(principal,None)

client=TestClient(app)
DOC=uuid4()
ROWS=[{"page":2,"ordinal":0,"content":"The lens focal length is 20 cm.","score":0.8}]

def test_grounded_answer(monkeypatch):
    monkeypatch.setattr(rag,"search",lambda doc,body,user:{"results":ROWS})
    monkeypatch.setattr(rag,"generate",lambda q,s:rag.Generated(claims=[rag.Claim(text="20 cm",source_ids=[1])]))
    r=client.post(f"/documents/{DOC}/answer",json={"question":"Focal length?"})
    assert r.status_code==200
    data=r.json()
    assert data["answer"]=="20 cm [1]" and data["citations"][0]["page"]==2
    assert data["document_id"]==str(DOC)

def test_invalid_citation():
    sources=rag.select_context(ROWS)
    result=rag.assemble(DOC,rag.Generated(claims=[rag.Claim(text="Invented",source_ids=[9])]),sources)
    assert result["status"]=="insufficient_evidence" and not result["citations"]

def test_abstain_without_context(monkeypatch):
    monkeypatch.setattr(rag,"search",lambda doc,body,user:{"results":[]})
    def fail(*args):
        raise AssertionError("Must not call generator")
    monkeypatch.setattr(rag,"generate",fail)
    r=client.post(f"/documents/{DOC}/answer",json={"question":"Unknown?"})
    assert r.json()["status"]=="insufficient_evidence"

def test_context_budget():
    assert rag.select_context(ROWS,budget=1)==[]

def test_generation_failure(monkeypatch):
    import httpx
    monkeypatch.setattr(rag,"search",lambda doc,body,user:{"results":ROWS})
    def fail(*args):
        raise httpx.ConnectError("offline")
    monkeypatch.setattr(rag,"generate",fail)
    assert client.post(f"/documents/{DOC}/answer",json={"question":"Focal length?"}).status_code==503
