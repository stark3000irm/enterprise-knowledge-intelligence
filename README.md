# Enterprise Knowledge Intelligence

Upload a PDF, search its contents and ask questions about a single document. Answers include page numbers and excerpts so you can check the evidence. The API abstains when retrieval finds no usable evidence or the generated citations are invalid.

This is a local development project. FastAPI handles uploads and access checks, PostgreSQL with pgvector stores text and embeddings, and Ollama runs the models. The React interface connects to the API through nginx. This independent V2 implementation uses AI-assisted code and still needs author review.

## Run locally

Use Docker with Compose v2, Python 3.12 and a running Ollama service. The commands below assume a fresh checkout and a private terminal.

```sh
git clone https://github.com/stark3000irm/enterprise-knowledge-intelligence.git
cd enterprise-knowledge-intelligence
ollama pull nomic-embed-text
ollama pull llama3.2:3b
python3 scripts/init_local.py
```

Save the editor key printed by the last command in a password manager. The script creates a private `.env` containing a random database password and the key's SHA-256 digest. It refuses to overwrite existing settings. For manual configuration or key rotation, see [deployment notes](docs/deployment.md).

```sh
docker compose up --build -d
curl --fail --retry 30 --retry-all-errors --retry-delay 2 http://127.0.0.1:8000/health/ready
```

1. Open the [workspace](http://127.0.0.1:8080), paste the key and choose **Connect**.
2. Upload a short, non-sensitive PDF with selectable text. The limit is 10 MiB and 200 pages. Encrypted PDFs and scans that need OCR are unsupported.
3. Select the document and ask a question about a specific passage. Expand the citations to compare the answer with that passage.
4. Disconnect to clear the workspace. Run `docker compose down` to stop the containers and keep the database volume.

The API container must reach Ollama at `http://host.docker.internal:11434` or the private `OLLAMA_URL` you set in `.env`. Readiness checks the database and pgvector. If uploads return 503, check the model connection and the 768-dimensional embedding configuration. Keep model traffic private because it includes document text.

## Authentication and API

Use **Authorize** in the [API docs](http://127.0.0.1:8000/docs) to enter a bearer key. All document routes require it. With no configured keys they reject requests. The health checks and interactive docs are available without a key.

| Method and path | Purpose | Access |
| --- | --- | --- |
| `POST /documents` | Upload a multipart field named `file` | Editor or admin |
| `GET /documents` | List visible documents | Signed-in users |
| `POST /documents/{id}/search` | Search with `{"query":"focal length","limit":5}` | Document readers |
| `POST /documents/{id}/answer` | Ask with `{"question":"What is the focal length?","limit":5}` | Document readers |
| `POST /documents/{id}/grants` | Share with `{"user_name":"alex"}` | Owner with editor rights or admin |
| `DELETE /documents/{id}/grants/{user_name}` | Revoke a share | Owner with editor rights or admin |

Admins can access every document. Other users can read their own documents and documents shared with their user name. Treat those names as persistent identities.

## Verify a checkout

For local Python tests, run these commands in a POSIX shell from the repository root.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip check
python -m pytest -q
```

Two integration tests skip without a live test stack. The system workflow creates disposable editor and reader keys, tests sharing and revocation, and runs a synthetic retrieval benchmark. To check the frontend separately, use Node.js 22 and run `cd frontend && npm ci --ignore-scripts && npm run build`.

## Scope and limits

CI exercises document isolation, access control and the answer format using deterministic test embeddings and mocked generation. The [evaluation notes](docs/evaluation.md) explain the benchmark. Real-model accuracy, resistance to malicious document instructions and production performance remain unverified. Valid citation IDs alone cannot establish factual accuracy. Review the [deployment notes](docs/deployment.md) before handling sensitive data.
