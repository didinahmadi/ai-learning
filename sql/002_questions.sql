-- 002_questions.sql — Phase 2 schema: questions (multiple-choice, book-scoped).
--
-- Idempotent: safe to re-run (IF NOT EXISTS / OR REPLACE everywhere).
-- Apply via the Supabase SQL Editor, or:
--   psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/002_questions.sql

begin;

-- ---------------------------------------------------------------------------
-- questions: one row per generated multiple-choice question, with its
-- source trace (book, chunks, pages) and review status.
-- ---------------------------------------------------------------------------
create table if not exists public.questions (
    id               uuid        primary key default gen_random_uuid(),
    book_id          uuid        not null references public.books (id) on delete cascade,
    question_text    text        not null check (length(btrim(question_text)) > 0),
    options          jsonb       not null check (jsonb_typeof(options) = 'array' and jsonb_array_length(options) = 4),
    correct_option   integer     not null check (correct_option between 0 and 3),
    explanation      text        not null check (length(btrim(explanation)) > 0),
    difficulty       text        not null check (difficulty in ('easy', 'medium', 'hard')),
    status           text        not null default 'draft'
                                 check (status in ('draft', 'needs_review', 'approved', 'rejected')),
    -- Provenance only: not a FK array, so a chunk re-upload/delete never blocks
    -- or silently breaks an existing question. Never invent IDs/pages here.
    source_chunk_ids uuid[]      not null check (array_length(source_chunk_ids, 1) > 0),
    source_pages     integer[]   not null check (array_length(source_pages, 1) > 0),
    generator_model  text        not null,
    created_at       timestamptz not null default now(),
    updated_at       timestamptz not null default now()
);

-- Supports "list questions for this book" (and future status filtering).
create index if not exists questions_book_id_idx on public.questions (book_id);

drop trigger if exists questions_set_updated_at on public.questions;
create trigger questions_set_updated_at
    before update on public.questions
    for each row execute function public.set_updated_at();

-- ---------------------------------------------------------------------------
-- Lock away from Supabase's public Data API, same as Phase 1 tables.
-- ---------------------------------------------------------------------------
alter table public.questions enable row level security;

do $$
begin
    if exists (select 1 from pg_roles where rolname = 'anon') then
        revoke all on public.questions from anon;
    end if;
    if exists (select 1 from pg_roles where rolname = 'authenticated') then
        revoke all on public.questions from authenticated;
    end if;
end
$$;

commit;
