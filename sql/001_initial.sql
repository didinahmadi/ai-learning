-- 001_initial.sql — Phase 1 schema: books + book_chunks with pgvector.
--
-- Idempotent: safe to re-run (IF NOT EXISTS / OR REPLACE everywhere).
-- Apply via the Supabase SQL Editor, or:
--   psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/001_initial.sql

begin;

-- pgvector. On Supabase this is a no-op if already enabled from the dashboard
-- (Database > Extensions), which installs it into the `extensions` schema;
-- that schema is on the default search_path, so `vector` resolves either way.
create extension if not exists vector;

-- ---------------------------------------------------------------------------
-- books: one row per uploaded PDF (identified by its SHA-256 fingerprint).
-- ---------------------------------------------------------------------------
create table if not exists public.books (
    id            uuid        primary key default gen_random_uuid(),
    title         text        not null,
    filename      text        not null,
    sha256        text        not null unique
                              check (sha256 ~ '^[0-9a-f]{64}$'),
    status        text        not null default 'processing'
                              check (status in ('processing', 'ready', 'failed')),
    page_count    integer     check (page_count is null or page_count >= 0),
    chunk_count   integer     not null default 0 check (chunk_count >= 0),
    error_message text,       -- safe, user-displayable message only; never secrets
    created_at    timestamptz not null default now(),
    updated_at    timestamptz not null default now()
);

-- ---------------------------------------------------------------------------
-- book_chunks: page-grounded passages + 384-d E5-small embeddings.
-- ---------------------------------------------------------------------------
create table if not exists public.book_chunks (
    id           uuid        primary key default gen_random_uuid(),
    book_id      uuid        not null references public.books (id) on delete cascade,
    chunk_index  integer     not null check (chunk_index >= 0),
    page_number  integer     not null check (page_number >= 1),  -- 1-based PDF page
    content      text        not null check (length(btrim(content)) > 0),
    embedding    vector(384) not null,  -- intfloat/multilingual-e5-small, L2-normalized
    created_at   timestamptz not null default now(),
    -- Deterministic chunk identity per book; prevents duplicate chunks on retry.
    -- Its index (book_id leading) also serves `WHERE book_id = $1` lookups,
    -- so no separate book_id index is needed.
    constraint book_chunks_book_id_chunk_index_key unique (book_id, chunk_index)
);

-- No ANN (HNSW/IVFFlat) index yet: exact scan over one book's chunks is fast
-- at POC scale and gives exact results. Add one only when measurements justify it.

-- ---------------------------------------------------------------------------
-- Keep books.updated_at current.
-- ---------------------------------------------------------------------------
create or replace function public.set_updated_at()
returns trigger
language plpgsql
set search_path = ''
as $$
begin
    new.updated_at := now();
    return new;
end;
$$;

drop trigger if exists books_set_updated_at on public.books;
create trigger books_set_updated_at
    before update on public.books
    for each row execute function public.set_updated_at();

-- ---------------------------------------------------------------------------
-- Lock tables away from Supabase's public Data API (PostgREST).
-- Tables in `public` are reachable with the anon/authenticated keys unless
-- RLS is on. RLS with NO policies denies those roles entirely; the FastAPI
-- backend connects as the table owner (postgres), which is not subject to RLS.
-- Real per-tenant policies come with auth in a later phase.
-- ---------------------------------------------------------------------------
alter table public.books       enable row level security;
alter table public.book_chunks enable row level security;

do $$
begin
    if exists (select 1 from pg_roles where rolname = 'anon') then
        revoke all on public.books, public.book_chunks from anon;
    end if;
    if exists (select 1 from pg_roles where rolname = 'authenticated') then
        revoke all on public.books, public.book_chunks from authenticated;
    end if;
end
$$;

commit;
