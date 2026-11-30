# Phase 1 API — PDF → RAG retrieval POC

Local-only FastAPI backend. See `../docs/PRD.md` and `../AGENTS.md` for scope.

## Setup

```bash
cd api
uv sync                      # Python 3.11+ (uses .venv)
cp .env.example .env         # then set DATABASE_URL
```

**Supabase:** create a Free project, then open **Connect → Session pooler** and copy the
connection string into `DATABASE_URL`. Use the Session pooler on the Free plan because the
direct-connection host is IPv6-only.

**Schema:** paste `../sql/001_initial.sql` into the Supabase SQL Editor and run it, or:

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f ../sql/001_initial.sql
```

The migration is idempotent, so you can run it again safely.

## Run

```bash
uv run uvicorn app.main:app --reload   # binds 127.0.0.1:8000
```

- Swagger UI: http://127.0.0.1:8000/docs
- `GET /health` checks that the process is up.
- `GET /health/db` checks the connection, the pgvector version and the expected tables.

## Tests

```bash
uv run pytest                                   # unit tests, no network
RUN_SUPABASE_TESTS=1 uv run pytest -m integration   # real Supabase, writes are rolled back
RUN_MODEL_TESTS=1 uv run pytest tests/test_embedding_model.py   # real E5 model, downloads weights
```

## Embedding benchmark (intfloat/multilingual-e5-small, Apple Silicon CPU)

- Model load (first call, lazy + cached after): **4.60s**
- Embedding 100 chunks (`embed_passages`): **0.61s**

Measured once via a local script; not a committed benchmark suite. Informs whether Phase 1
ingestion can stay synchronous (AGENTS.md rule: add queueing only when latency proves it's needed).
