"""Small reproducible retrieval smoke benchmark, not a production quality study."""
import os
import time
import json
import statistics
import httpx
import fitz

def pdf(text):
    with fitz.open() as doc:
        doc.new_page().insert_text((72,72),text)
        return doc.tobytes()

def main():
    cases=[("Optics","The lens focal length is 20 cm.","focal length","20 cm"),
           ("Finance","The quarterly revenue is 42 million.","quarterly revenue","42 million"),
           ("Physics","The particle mass is 5 kilograms.","particle mass","5 kilograms")]
    hits=0
    times=[]
    with httpx.Client(base_url=os.getenv("INTEGRATION_URL","http://localhost:8000"),
        headers={"Authorization":"Bearer "+os.environ["BENCHMARK_API_KEY"]},timeout=120) as client:
        for name,text,query,expected in cases:
            r=client.post("/documents",files={"file":(name+".pdf",pdf(text),"application/pdf")})
            r.raise_for_status()
            start=time.perf_counter()
            r=client.post("/documents/"+r.json()["document_id"]+"/search",json={"query":query,"limit":1})
            r.raise_for_status()
            times.append((time.perf_counter()-start)*1000)
            rows=r.json()["results"]
            hits+=bool(rows and expected in rows[0]["content"])
    print(json.dumps({"cases":len(cases),"hit_at_1":hits/len(cases),"median_latency_ms":statistics.median(times),
        "note":"Single-chunk synthetic documents; plumbing smoke test only."}))
    if hits!=len(cases):
        raise SystemExit(1)

if __name__=="__main__":
    main()
