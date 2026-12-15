# Enterprise Knowledge Intelligence

Independent V2 implementation of a document intelligence platform. Original local code has not been imported. AI-assisted implementation requires author review.

## Phase 1
FastAPI, PostgreSQL/pgvector, Docker Compose, health endpoints and CI. RAG, authentication, frontend and production deployment are future work.

## Local setup
Copy `.env.example` to `.env`, replace the development password, then run `docker compose up --build`. Visit http://localhost:8000/docs. `/health/live` checks the API; `/health/ready` checks database connectivity and pgvector availability. This is a local development configuration, not production hardened.

Run `pip install -r requirements-dev.txt` and `python -m pytest` for unit tests. CI additionally checks a real pgvector database.
