import os
import logging
import psycopg
from fastapi import FastAPI, HTTPException

app = FastAPI(title="Enterprise Knowledge Intelligence", version="0.1.0")
logger = logging.getLogger(__name__)

def check_database():
    with psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB", "eki"),
        user=os.getenv("POSTGRES_USER", "eki"),
        password=os.getenv("POSTGRES_PASSWORD", ""),
        connect_timeout=3,
    ) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT extversion FROM pg_extension WHERE extname = 'vector'")
            if cur.fetchone() is None:
                raise RuntimeError("pgvector extension unavailable")

@app.get("/health/live")
def live():
    return {"status": "ok"}

@app.get("/health/ready")
def ready():
    try:
        check_database()
    except (psycopg.Error, RuntimeError):
        logger.warning("Database readiness check failed")
        raise HTTPException(status_code=503, detail="Database unavailable")
    return {"status": "ready"}
