import os
import fitz
import pytest
import httpx
from app.documents import extract_chunks, embed

def pdf_bytes(text):
    with fitz.open() as pdf:
        page = pdf.new_page()
        page.insert_text((72,72),text)
        return pdf.tobytes()

def test_page_chunks():
    assert extract_chunks(pdf_bytes("physics optics")) == [(1,"physics optics")]

def test_hash_embedding(monkeypatch):
    monkeypatch.setenv("EMBEDDING_BACKEND","hash-test")
    a,b = embed(["optics","optics"])
    assert a == b and len(a) == 768

@pytest.mark.skipif(not os.getenv("INTEGRATION_URL"), reason="requires running database and API")
def test_document_isolation():
    base = os.environ["INTEGRATION_URL"]
    with httpx.Client(base_url=base, timeout=30, headers={"Authorization":"Bearer "+os.environ["BENCHMARK_API_KEY"]}) as client:
        ids=[]
        for text in ["optics lenses photons","finance accounting revenue"]:
            r=client.post("/documents",files={"file":("test.pdf",pdf_bytes(text),"application/pdf")})
            assert r.status_code == 201, r.text
            ids.append(r.json()["document_id"])
        r=client.post(f"/documents/{ids[0]}/search",json={"query":"finance"})
        assert r.status_code == 200, r.text
        rows=r.json()["results"]
        assert rows and all("finance" not in x["content"] and x["page"]==1 for x in rows)
