import os
import logging
from contextlib import asynccontextmanager
import psycopg
from fastapi import FastAPI, HTTPException
from app.documents import router, init_schema
from app.rag import router as rag_router

@asynccontextmanager
async def lifespan(app):
    init_schema()
    yield

app = FastAPI(title="Enterprise Knowledge Intelligence", version="0.3.0", lifespan=lifespan)
app.include_router(router)
app.include_router(rag_router)
logger = logging.getLogger(__name__)

def check_database():
    with psycopg.connect(host=os.getenv("POSTGRES_HOST","localhost"), port=os.getenv("POSTGRES_PORT","5432"),
        dbname=os.getenv("POSTGRES_DB","eki"), user=os.getenv("POSTGRES_USER","eki"),
        password=os.getenv("POSTGRES_PASSWORD",""), connect_timeout=3) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT extversion FROM pg_extension WHERE extname = 'vector'")
            if cur.fetchone() is None:
                raise RuntimeError("pgvector extension unavailable")

@app.get("/health/live")
def live():
    return {"status":"ok"}

@app.get("/health/ready")
def ready():
    try:
        check_database()
    except (psycopg.Error, RuntimeError):
        logger.warning("Database readiness check failed")
        raise HTTPException(503, "Database unavailable")
    return {"status":"ready"}
