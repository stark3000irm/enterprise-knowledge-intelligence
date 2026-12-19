# Local deployment and key management

The default Compose configuration publishes the API and workspace on loopback ports 8000 and 8080. The database stays inside the Compose network. Run Compose from the project root so it loads both YAML files. Use a trusted machine and synthetic documents for evaluation.

## Configure or rotate access

For a new database, `python3 scripts/init_local.py` creates a local editor and random database password. To set up manually, copy `.env.example` to `.env`, restrict it to your account and set a unique random database password. Never commit local settings or paste credentials into an issue or log.

For each additional user or replacement key, run the following in a private terminal.

```sh
python3 - <<'PY'
import hashlib, secrets
key = secrets.token_urlsafe(32)
print("Save privately", key)
print("Use in API_KEY_HASHES", hashlib.sha256(key.encode()).hexdigest())
PY
```

Use a comma-separated list of `name:role:sha256hex` entries for `API_KEY_HASHES`. Valid roles are `reader`, `editor` and `admin`. Use distinct keys and names. Store the raw key privately and put only its digest in the list. Replacing the digest for the same user preserves access. Removing it revokes that key after you recreate the API with `docker compose up -d --force-recreate api`. Never reuse a departed user's name, since ownership and grants use names.

A populated PostgreSQL volume retains its original database password. Changing the environment alone does not rotate that password. Keep the volume backed up and coordinate the database role update with the configuration change.

## Model connectivity

Pull `nomic-embed-text` and `llama3.2:3b` on the model host. Docker Desktop normally resolves `host.docker.internal`. On Linux the Compose override maps it to the host gateway, which may be unable to reach a loopback-only Ollama service. Use a private interface reachable from the API container with firewall restrictions. Never expose the model port to the internet.

Use `EMBEDDING_MODEL` for a compatible 768-dimensional embedding model, `GENERATION_MODEL` for generation and `RAG_MIN_SCORE` for the retrieval threshold (default 0.25). Changing the embedding model requires re-ingesting affected documents. Keep the synthetic `hash-test` backend confined to tests.

## Before hosting for others

This stack has no automated production deployment. Plan TLS, managed identity, private networking, request limits, PDF processing isolation, audit logging, encrypted backups and restore tests. Review schema changes, dependencies and container images before deployment. Retain a known-good image and database backup for rollback. Evaluate the real models against a held-out corpus and arrange an independent security review.
