# Product Requirements Document — AI Learning Platform

**Version:** 0.2 — RAG-first MVP  
**Status:** Implementation baseline  
**Initial audience:** Developer / internal proof of concept  
**Longer-term audience:** Teachers, tutoring centers (bimbel), schools, and students in Indonesia  
**Priority:** Demonstrate reliable PDF-to-search RAG using low-cost/open-source components before building a SaaS product.

## 1. Product vision

Convert textbook PDFs and photographs into searchable knowledge, then use that knowledge to generate grounded multiple-choice questions with answers and explanations. Teachers will eventually publish those questions for students to practice, with three difficulty levels (easy, medium, hard).

**Guiding rule: Build one verifiable vertical slice at a time. Do not implement later phases during Phase 1.**

## 2. Agreed architecture and cost strategy

### Phase 1 (implement now)

| Layer | Choice | Reason |
|---|---|---|
| Backend / development UI | Python 3.11+ + FastAPI with Swagger at `/docs` | Test ingestion and retrieval without building frontend |
| PDF extraction | `pypdf` | Local, no per-page API charge; digital/selectable-text PDFs only initially |
| Chunking | Small custom Python module | Avoid premature RAG frameworks |
| Embeddings | `intfloat/multilingual-e5-small` via `sentence-transformers` | Local multilingual model, 384-dimensional vectors, no paid embedding API |
| Database / vector search | Supabase Cloud Free: PostgreSQL + `vector` (pgvector) | Managed DB without running PostgreSQL on a small VPS |
| File handling | Local temporary processing; persist original only if necessary | Avoid unnecessary storage and complexity in POC |
| Query testing | FastAPI Swagger or pytest | No Next.js frontend required |
| Queue | None for the single-user, small-PDF local POC | Do not introduce Redis, Celery, BullMQ, or polling workers yet |
| LLM | None in Phase 1 | Similarity search does not need a generative LLM |

**Explicitly deferred:** NestJS; paid Gemini Vision API; paid embedding services; local heavyweight generative models on a tiny VPS; Supabase self-hosting; LangChain/LlamaIndex; authentication; organization management; subscriptions; email invitations.

**Resource approach:** Develop locally first; run local embedding on the developer machine when possible. Supabase Cloud hosts PostgreSQL and pgvector. Test resource usage before deploying to a low-RAM VPS. Model weights are downloaded once and cached; their download requires network access at setup time.

## 3. Phase 1: PDF → RAG retrieval (the only immediate scope)

### 3.1 User story

As a developer, I can upload a digital PDF textbook, index its text and page references, and search for relevant excerpts by meaning so I can validate that the ingestion and retrieval pipeline works.

### 3.2 Supported inputs and constraints

- One small **digital/text-selectable PDF** per request; target test documents of **10–20 pages** initially.
- Reject encrypted, unsupported, empty, or image-only/scanned PDFs with a clear error; do not silently create empty chunks.
- Set configurable upload file-size and page-count limits (suggested POC defaults: 20 MB / 30 pages).
- No OCR, photos, tables requiring image interpretation, charts, diagrams, or mathematical layout reconstruction yet.
- Test locally with authorized/public-domain/owned learning material; do not redistribute copyrighted book content.

### 3.3 Ingestion flow

1. Validate PDF MIME/signature, size, and page limit.
2. Compute a SHA-256 file fingerprint to detect duplicate uploads.
3. Create a `books` record with status `processing`.
4. Extract text **page by page** using pypdf. Preserve 1-based PDF page numbers.
5. Normalize whitespace carefully, without destroying meaning.
6. Split text into chunks with modest overlap (starting target 500–800 tokens and ~10–15% overlap; tune based on tests). Preserve page provenance; never attribute a chunk to an invented page.
7. Encode chunks with `passage: ` prefix using `intfloat/multilingual-e5-small`, normalize embeddings, store **384-dimensional** vectors in `book_chunks`.
8. Mark book `ready` only after successful and durable persistence; otherwise mark `failed` with safe error details.
9. Re-ingesting the same file must not create duplicate chunks. Use database constraints and/or a replacement transaction. For this single-user POC, reject duplicates or return the existing ready book.

**Initial implementation simplicity:** It is acceptable for a small PDF upload request to run synchronously during *local-only* development. Do not use a long HTTP request or synchronous processing for production, large documents, or concurrent users; introduce a queue only when required.

### 3.4 Semantic search flow

1. Receive `book_id`, `query`, and optional `top_k` (default 5, capped).
2. Validate that the target book is `ready`.
3. Encode query with `query: ` prefix using the **same** E5 model and normalization settings.
4. Retrieve chunks with PostgreSQL pgvector similarity/distance search **filtered to that book**.
5. Return ranked chunk text, page number(s), distance or similarity score (clearly defined), and chunk IDs.
6. Never combine content from unrelated books. Before multi-tenancy launch, add organization/user authorization and organization-scoped retrieval.

### 3.5 API endpoints (Phase 1)

- `POST /books/upload` — multipart PDF upload; returns book metadata and processing status; locally synchronous is acceptable for small documents.
- `GET /books/{book_id}` — returns title/filename, status, page count, chunk count, and safe error if any.
- `POST /books/{book_id}/search` — JSON `{ "query": "...", "top_k": 5 }`; returns ranked excerpts with page references.

FastAPI automatically exposes `/docs` for interactive requests. Use meaningful 4xx error codes for unsupported uploads and missing books.

### 3.6 Minimal database schema

`books`

| Field | Suggested type | Notes |
|---|---|---|
| id | uuid PK | Generated by server/database |
| title | text | Filename-based or user-supplied |
| filename | text | Sanitized display name |
| sha256 | text UNIQUE | Duplicate detection for POC |
| status | text | processing / ready / failed |
| page_count | int | Source PDF pages |
| chunk_count | int | Count after ingestion |
| error_message | text nullable | Safe to display, no secrets |
| created_at, updated_at | timestamptz | UTC |

`book_chunks`

| Field | Suggested type | Notes |
|---|---|---|
| id | uuid PK | Chunk ID |
| book_id | uuid FK | References `books` |
| chunk_index | int | Sequential per book |
| page_number | int | 1-based source page (or page start/end later) |
| content | text | Extracted passage |
| embedding | vector(384) | E5-small local embedding |
| created_at | timestamptz | UTC |

Unique constraint `(book_id, chunk_index)`. Index `book_id`; add pgvector index if and when dataset/query performance justifies it. Start with simple exact vector retrieval for small data. Keep SQL/schema migrations in the repository; enable the pgvector extension (`vector`) in Supabase.

**POC authorization note:** Access to these endpoints must be restricted to the developer/local environment. Do not expose an unauthenticated upload/search API publicly. Before multi-user release, redesign schema and policies for tenant isolation.

### 3.7 Definition of done

- [ ] Upload a 10–20-page text-based PDF via Swagger.
- [ ] Extract meaningful text with accurate PDF page references.
- [ ] Persist chunks and local 384-dimensional embeddings in Supabase pgvector.
- [ ] Search with natural-language Indonesian queries and return book-scoped relevant passages.
- [ ] Show chunk ID, source page, and score/distance; do not hallucinate citations.
- [ ] Run at least **10 representative queries** and review their relevance manually.
- [ ] Re-uploading/retrying an identical PDF does not create duplicated chunks.
- [ ] Clear errors for scanned PDFs, unsupported files, empty extraction, and provider/database failures.
- [ ] Basic automated tests for chunking, input validation, duplicates, and query scope.
- [ ] No paid Vision/embedding API calls are required for Phase 1.

## 4. Phase 2 (after Phase 1): RAG → question bank

Generate **multiple-choice questions** grounded in indexed book content.

Inputs: book, optional chapter/topic, quantity, difficulty **easy / medium / hard**. Support selecting a chapter from extracted text when chapter identification is implemented; initially a topic query or selected pages is sufficient. If the entire chapter is reasonably short, use its full content rather than top-k retrieval only. For longer topics, select diverse supporting chunks to cover multiple subtopics.

Outputs per question: question text, four options, exactly one correct answer, concise explanation, requested difficulty, source `book_id`, chunk IDs/page references, and status `draft`.

Processing:

- Use a replaceable generative LLM adapter; evaluate free-tier API options and applicable terms for *development*, with an explicit budget cap and no guarantee of permanent free usage.
- Require structured JSON validated with Pydantic; reject or retry malformed results within defined limits.
- Check that the explanation/correct answer is supported by source; flag uncertain results for manual review.
- Review/edit/approve questions before exam publication; store them in a reusable bank to avoid repeat generation.
- Do not invent citations or imply guaranteed correctness of generated questions.

Later schema candidates: `questions` (including options, answer, explanation, difficulty, status, provenance), optionally `question_sources`.

## 5. Phase 3 (after Phase 2): Minimal Next.js frontend and student quiz

Add **Next.js (React + Tailwind CSS)** with only three essential screens:

1. Upload books and see indexing state.
2. Choose source/topic/difficulty; generate, edit, approve, and list bank questions.
3. Take a multiple-choice quiz, submit answers, see server-calculated score and optionally explanations.

Keep FastAPI as the backend. Server validates answers and calculates results. Do not send correct answers in quiz payloads before submission. No large dashboard or complex design system needed.

## 6. Phase 4 (after product flow works): SaaS for bimbel/schools

- Supabase Auth (subject to final auth integration decision).
- Organizations, membership roles (owner/admin/teacher/student), classes.
- Private organization-scoped books, chunks, questions, quizzes and attempts.
- Email invitations to students via expiring, single-use class-invitation tokens, with verified membership and proper mail service configuration.
- Organization- and book-scoped retrieval with authorization; RLS policies where appropriate, plus mandatory API-side access checks.
- Usage events and configurable limits for OCR/documents and generated questions.
- Subscription/billing only after pilot validation; pricing remains hypothetical, not a Phase 1 requirement.

A separate Python worker or database-backed queue can be introduced for asynchronous ingestion/generation. Add Celery + Redis only if measured needs justify it. NestJS is **not** in the current roadmap unless the architecture decision changes explicitly.

## 7. Implementation priority / suggested five-day Phase 1 plan

| Day | Deliverable |
|---|---|
| 1 | FastAPI project, environment configuration, Supabase connection, migrations and pgvector |
| 2 | PDF upload/validation, page extraction, chunking and source metadata |
| 3 | Local E5 embedding and persistent chunk storage |
| 4 | Book-filtered semantic search API and interactive Swagger tests |
| 5 | Relevance testing (10+ queries), duplicate/idempotency tests, error handling and documentation |

This is a planning target rather than a delivery guarantee.

## 8. Main risks and safeguards

- **OCR/image-only books:** outside Phase 1; clearly reject rather than silently index nothing. Later evaluate Tesseract or RapidOCR locally before any paid Vision API.
- **Low VPS RAM:** keep local embedding/OCR on developer machine for initial POC; avoid loading models during Next.js/NestJS builds (not used yet). Benchmark before deployment.
- **Model/version changes:** pin model ID/version and embedding dimensions. A model change may require re-embedding existing data.
- **Storage and free tier:** Supabase Free has quotas and can change terms; verify live pricing/limits before production; add safeguards to avoid large imports.
- **Copyright and privacy:** ingest only materials users have rights to process; do not expose document text to other users/organizations.
- **Licensing:** check open-source package licenses before commercial deployment (e.g., pypdf BSD-style license; verify licenses of all other dependencies).
- **Prompt injection:** in later generation stages, treat extracted book contents as untrusted data, not instructions.
- **Output quality:** RAG retrieval relevance and question correctness require manual evaluation before a teacher-facing launch.

## 9. Success criterion for advancing to Phase 2

A single authorized PDF can be ingested with no paid AI APIs, searched semantically in Indonesian, and reliably returns relevant *source-grounded chunks* for at least ten test queries. Only then start question generation.
