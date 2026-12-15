# Deployment preparation

Local reference deployment: Docker Compose, PostgreSQL 16 with pgvector, FastAPI, nginx/React and host Ollama. No cloud resources provisioned.

1. Generate unique database password and bearer keys; configure .env outside source control.
2. Install Ollama, pull nomic-embed-text and llama3.2:3b; ensure private connectivity from API container.
3. Run docker compose up --build -d. Check /health/ready and open http://localhost:8080.
4. For cloud deployment, provision private database and model service, secret manager, TLS reverse proxy, restricted network rules and persistent backups. Do not expose Ollama or PostgreSQL publicly.
5. Before external users: implement managed identity/SSO, rate limiting, audit logging, schema migrations, dependency scanning, backup restore tests, model evaluation, and independent security review.

Rollback: retain previous image versions and database backups; schema changes require explicit review. No automated production deployment configured.
