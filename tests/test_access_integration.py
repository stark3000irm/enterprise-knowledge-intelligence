import os
import pytest
import httpx
import fitz

@pytest.mark.skipif(not os.getenv("SECURITY_INTEGRATION"),reason="requires configured live API")
def test_cross_user_access():
    with fitz.open() as doc:
        doc.new_page().insert_text((72,72),"private optical specification")
        data=doc.tobytes()
    with httpx.Client(base_url=os.environ["INTEGRATION_URL"],timeout=30) as c:
        a={"Authorization":"Bearer "+os.environ["BENCHMARK_API_KEY"]}
        b={"Authorization":"Bearer "+os.environ["TEST_READER_KEY"]}
        r=c.post("/documents",headers=a,files={"file":("private.pdf",data)})
        assert r.status_code==201,r.text
        path="/documents/"+r.json()["document_id"]
        assert c.post(path+"/search",headers=b,json={"query":"optical"}).status_code==404
        assert c.post(path+"/answer",headers=b,json={"question":"optical"}).status_code==404
        assert c.post(path+"/grants",headers=a,json={"user_name":"reader"}).status_code==204
        assert c.post(path+"/search",headers=b,json={"query":"optical"}).status_code==200
        assert c.delete(path+"/grants/reader",headers=a).status_code==204
        assert c.post(path+"/search",headers=b,json={"query":"optical"}).status_code==404
