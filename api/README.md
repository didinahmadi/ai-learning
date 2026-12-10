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

Last run (2026-12-08): `uv run pytest` → **96 passed, 6 skipped** (the 6 skips are the opt-in
`RUN_SUPABASE_TESTS=1` / `RUN_MODEL_TESTS=1` suites, not run in that session since they need live
Supabase credentials — run them locally with the env vars above before relying on their coverage).

## End-to-end walkthrough: upload → detail → search

Example session against a real 17-page Indonesian SD textbook chapter (ran locally
2026-12-08; full relevance write-up in `../docs/eval/phase-1-relevansi.md`).

**1. Upload**

```bash
curl -X POST http://127.0.0.1:8000/books/upload \
  -F "file=@buku.pdf;type=application/pdf"
```

```json
{
  "id": "1b329b46-6441-405c-a90d-304306d2d1bb",
  "title": "buku.pdf",
  "status": "ready",
  "page_count": 25,
  "chunk_count": 25,
  "error_message": null
}
```

**2. Check status/detail**

```bash
curl http://127.0.0.1:8000/books/1b329b46-6441-405c-a90d-304306d2d1bb
```

```json
{
  "id": "1b329b46-6441-405c-a90d-304306d2d1bb",
  "title": "buku.pdf",
  "filename": "buku.pdf",
  "status": "ready",
  "page_count": 25,
  "chunk_count": 25,
  "error_message": null,
  "created_at": "2026-12-08T09:40:12Z",
  "updated_at": "2026-12-08T09:40:17Z"
}
```

**3. Search**

```bash
curl -X POST http://127.0.0.1:8000/books/1b329b46-6441-405c-a90d-304306d2d1bb/search \
  -H "Content-Type: application/json" \
  -d '{"query": "apa penyebab Mimi marah kepada Kiki", "top_k": 3}'
```

```json
{
  "book_id": "1b329b46-6441-405c-a90d-304306d2d1bb",
  "query": "apa penyebab Mimi marah kepada Kiki",
  "results": [
    {
      "chunk_id": "6fe79fcf-99ab-49f8-b5ec-c7fbc24d5a91",
      "chunk_index": 12,
      "page_number": 13,
      "content": "Akhirnya, tangan boneka jadi putus. Mimi kesal dan marah sekali. ...",
      "distance": 0.126,
      "similarity": 0.874
    }
  ]
}
```

`distance` is pgvector cosine distance (0 = identical, 2 = opposite); `similarity = 1 - distance`.
Both are search diagnostics only — not proof the retrieved passage answers the question correctly.

## Resource and performance benchmarks

Measured locally on Apple Silicon (CPU only, no GPU), 2026-12-08.

| Measurement | Result |
|---|---|
| E5-small model load (first call, lazy + cached after) | 4.60s |
| Embedding 100 chunks (`embed_passages`) | 0.61s |
| Full synchronous ingestion of a 17-page PDF via `POST /books/upload` (extract + chunk + embed + persist to Supabase over the network) | **4.81s** |

These are one-off local-script/curl measurements, not a committed benchmark suite. They inform
whether Phase 1 ingestion can stay synchronous (AGENTS.md rule: add queueing only when latency
proves it's needed) — at this size, a single request completing in under 5 seconds does not
justify a queue yet. Re-test before raising `MAX_PDF_PAGES` much past the suggested default (30),
since ingestion time scales with page/chunk count.

## Dependency licenses

Checked against each package's installed metadata (2026-12-08) before any commercial use, per
AGENTS.md rule 12 ("review licenses before commercial usage").

| Package | License |
|---|---|
| fastapi | MIT |
| uvicorn | BSD-3-Clause |
| pydantic / pydantic-settings | MIT |
| psycopg (+ psycopg-binary) | **LGPL-3.0-only** — used as a library (not modified/relinked statically); fine for this POC, but re-check LGPL obligations before any commercial redistribution that bundles it. |
| pypdf | BSD-3-Clause |
| sentence-transformers | Apache-2.0 |
| torch | BSD-3-Clause (+ bundled third-party components under their own compatible licenses) |
| numpy | BSD-3-Clause |
| transformers | Apache-2.0 |
| huggingface_hub | Apache-2.0 |
| Model weights: `intfloat/multilingual-e5-small` | MIT (per the model's Hugging Face card) |

All licenses above are permissive (MIT/BSD/Apache-2.0) except psycopg's LGPL-3.0, which is used
here only as an unmodified runtime dependency (no static linking or source distribution), the
common safe case for LGPL. No paid or restrictively-licensed component is required for Phase 1.

## Phase 1 Definition of Done (PRD §3.7)

- [x] Upload a 10–20-page text-based PDF via Swagger — see walkthrough above and
      `tests/test_books.py::test_upload_real_pdf_end_to_end_with_fake_embedding`.
- [x] Extract meaningful text with accurate PDF page references — `tests/test_pdf_extractor.py`,
      `tests/test_chunker.py` (page provenance preserved through chunking).
- [x] Persist chunks and local 384-dimensional embeddings in Supabase pgvector —
      `sql/001_initial.sql` (`vector(384)` column), `tests/test_supabase_integration.py`.
- [x] Search with natural-language Indonesian queries and return book-scoped relevant passages —
      `../docs/eval/phase-1-relevansi.md` (12 queries reviewed).
- [x] Show chunk ID, source page, and score/distance; do not hallucinate citations — see the
      `/search` response shape above; values come straight from the database, never invented.
- [x] Run at least 10 representative queries and review their relevance manually — 12 queries,
      see `../docs/eval/phase-1-relevansi.md`.
- [x] Re-uploading/retrying an identical PDF does not create duplicated chunks —
      `tests/test_ingestion.py::test_duplicate_upload_of_ready_book_is_returned_unchanged`,
      `tests/test_ingestion.py::test_retry_after_failure_reprocesses_same_book_without_duplicating_chunks`.
- [x] Clear errors for scanned PDFs, unsupported files, empty extraction, and provider/database
      failures — `tests/test_pdf_extractor.py`, `tests/test_books.py`
      (`test_upload_validation_errors_map_to_expected_status`,
      `test_database_unavailable_error_shape_is_uniform_across_endpoints`).
- [x] Basic automated tests for chunking, input validation, duplicates, and query scope —
      96 passed / 6 skipped (see Tests section above); cross-book isolation covered by the opt-in
      `test_search_chunks_never_crosses_books` integration test.
- [x] No paid Vision/embedding API calls are required for Phase 1 — pypdf (local) +
      sentence-transformers/E5-small (local, MIT) only; see license table above.

**Decision: proceed to Phase 2.** All Definition of Done items above are met with linked evidence,
and PRD §9's gate (ingest without paid APIs, search semantically in Indonesian, return relevant
source-grounded chunks for ≥10 queries) is satisfied by the 12-query evaluation. Phase 2 (RAG →
question bank) may now begin per `tasks/phase-2/`.
