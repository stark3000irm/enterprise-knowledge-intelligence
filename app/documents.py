import os
import math
import hashlib
import re
from uuid import UUID, uuid4
import fitz
import httpx
import psycopg
from psycopg.rows import dict_row
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/documents", tags=["documents"])
MAX_BYTES = 10 * 1024 * 1024
DIM = 768

def connect():
    return psycopg.connect(host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"), dbname=os.getenv("POSTGRES_DB", "eki"),
        user=os.getenv("POSTGRES_USER", "eki"), password=os.getenv("POSTGRES_PASSWORD", ""),
        connect_timeout=3, row_factory=dict_row)

def init_schema():
    with connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS documents (
            id uuid PRIMARY KEY, filename text NOT NULL, embedding_model text NOT NULL)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS chunks (
            document_id uuid REFERENCES documents(id) ON DELETE CASCADE,
            ordinal integer NOT NULL, page integer NOT NULL, content text NOT NULL,
            embedding vector(768) NOT NULL, PRIMARY KEY(document_id, ordinal))""")

def extract_chunks(data):
    result = []
    with fitz.open(stream=data, filetype="pdf") as pdf:
        if pdf.needs_pass or len(pdf) > 200:
            raise ValueError("Encrypted or oversized PDF")
        for i, page in enumerate(pdf, 1):
            words = page.get_text().split()
            for start in range(0, len(words), 160):
                result.append((i, " ".join(words[start:start+200])))
                if start+200 >= len(words):
                    break
                if len(result) > 3000:
                    raise ValueError("Too many chunks")
    if not result:
        raise ValueError("No extractable text; OCR is not supported")
    return result

def model_id():
    if os.getenv("EMBEDDING_BACKEND", "ollama") == "hash-test":
        return "hash-test-v1"
    return "ollama:" + os.getenv("EMBEDDING_MODEL", "nomic-embed-text")

def embed(texts):
    if model_id() == "hash-test-v1":
        vectors = []
        for text in texts:
            v = [0.0]*DIM
            for token in re.findall(r"\w+", text.lower()):
                v[int.from_bytes(hashlib.sha256(token.encode()).digest()[:8], "big") % DIM] += 1
            vectors.append(v)
    else:
        vectors = []
        for start in range(0, len(texts), 16):
            response = httpx.post(os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")+"/api/embed",
                json={"model": model_id().split(":",1)[1], "input": texts[start:start+16]}, timeout=120)
            response.raise_for_status()
            vectors.extend(response.json()["embeddings"])
    if len(vectors) != len(texts):
        raise ValueError("Embedding count mismatch")
    for v in vectors:
        if len(v) != DIM or not all(math.isfinite(x) for x in v) or not any(v):
            raise ValueError("Invalid embedding; expected nonzero 768-dimensional vector")
    return vectors

def literal(v):
    return "[" + ",".join(str(float(x)) for x in v) + "]"

@router.post("", status_code=201)
def ingest(file: UploadFile = File(...)):
    data = file.file.read(MAX_BYTES+1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "PDF exceeds 10 MiB")
    try:
        chunks = extract_chunks(data)
    except (ValueError, RuntimeError):
        raise HTTPException(422, "Unreadable PDF or extraction limit exceeded")
    try:
        vectors = embed([text for _, text in chunks])
    except (ValueError, httpx.HTTPError, KeyError):
        raise HTTPException(503, "Embedding service unavailable or incompatible")
    doc_id = uuid4()
    with connect() as conn:
        conn.execute("INSERT INTO documents VALUES (%s,%s,%s)", (doc_id, file.filename or "document.pdf", model_id()))
        with conn.cursor() as cur:
            cur.executemany("INSERT INTO chunks VALUES (%s,%s,%s,%s,%s::vector)",
                [(doc_id,i,page,text,literal(v)) for i,((page,text),v) in enumerate(zip(chunks,vectors))])
    return {"document_id":doc_id,"chunks":len(chunks)}

class Search(BaseModel):
    query: str = Field(min_length=1,max_length=2000)
    limit: int = Field(default=5,ge=1,le=20)

@router.post("/{document_id}/search")
def search(document_id: UUID, body: Search):
    with connect() as conn:
        doc = conn.execute("SELECT embedding_model FROM documents WHERE id=%s",(document_id,)).fetchone()
        if not doc:
            raise HTTPException(404,"Document not found")
        if doc["embedding_model"] != model_id():
            raise HTTPException(409,"Embedding model mismatch; reingest document")
        try:
            v = literal(embed([body.query])[0])
        except (ValueError,httpx.HTTPError,KeyError):
            raise HTTPException(503,"Embedding service unavailable or incompatible")
        rows = conn.execute("""SELECT page, ordinal, content, 1-(embedding <=> %s::vector) AS score
            FROM chunks WHERE document_id=%s ORDER BY embedding <=> %s::vector, ordinal LIMIT %s""",
            (v,document_id,v,body.limit)).fetchall()
    return {"document_id":document_id,"results":rows}
