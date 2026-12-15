# Enterprise Knowledge Intelligence

Independent V2 implementation. Original local code not imported. AI-assisted code requires author review.

## Phase 1–2
FastAPI, PostgreSQL/pgvector, Docker Compose, PDF ingestion, page-aware overlapping chunks, configurable embeddings and document-scoped cosine retrieval. No authentication yet: document IDs are not access control. Local development only.

## Run
Copy .env.example to .env and change password. Install Ollama on host and pull nomic-embed-text (768 dimensions). Configure OLLAMA_URL if needed; container must reach the host service. Run docker compose up --build. Open http://localhost:8000/docs. POST /documents with multipart file; POST /documents/{document_id}/search with query and limit. PDFs limited to 10 MiB and 200 pages; scanned PDFs require future OCR support.

CI uses deterministic hash-test embeddings to verify plumbing and isolation, not semantic quality. Real Ollama embeddings and retrieval quality remain unvalidated. Schema creation is startup-based; migrations and indexing are future work. Run pip install -r requirements-dev.txt and python -m pytest.

## Phase 3: RAG answers
Pull llama3.2:3b in Ollama. POST /documents/{document_id}/answer with {"question":"...","limit":5}. Context is document-scoped, score-filtered and bounded to 12,000 characters. Responses include page/chunk citations; invalid citation IDs or insufficient evidence cause abstention. RAG_MIN_SCORE defaults to 0.25 and requires calibration. GENERATION_MODEL defaults to llama3.2:3b. CI mocks generation and retrieval for contract tests; actual LLM accuracy, entailment, prompt-injection robustness and latency are not established. Citation ID validation is not factual verification. No authentication yet; do not expose to untrusted users.

## Phase 4: access control
Operator-provisioned bearer keys: generate a random key with python -c "import secrets; print(secrets.token_urlsafe(32))", then SHA-256 hash it. Set API_KEY_HASHES in .env to comma-separated name:role:hash entries. Roles admin/editor/reader; editors upload and grant/revoke read access to owned documents; admins can access all; readers access owned/shared documents only. Existing ownerless documents are admin-only. No keys configured means protected endpoints deny all requests. Use HTTPS outside localhost; key rotation is manual. This is not SSO or production identity management.

## Phases 5–6
React/TypeScript workspace at http://localhost:8080 via nginx. Enter an operator-provisioned bearer key, upload PDF, select document and ask questions with expandable citations. Keys are held in memory, not browser storage. CI builds the UI and runs system smoke tests, access isolation and a synthetic retrieval benchmark. See docs/deployment.md and docs/evaluation.md. Cloud deployment, real-model quality evaluation, production hardening and author review remain outstanding. Frontend dependencies are pinned at top level but a lockfile is not yet committed.
