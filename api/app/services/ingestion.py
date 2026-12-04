"""Orchestrates PDF -> validate -> chunk -> embed -> persist, end to end."""

import hashlib
import logging
import re
from datetime import datetime, timezone

import psycopg

from app.config import Settings
from app.repositories.books import (
    ChunkWithEmbedding,
    create_book,
    get_book_by_sha256,
    mark_failed,
    mark_ready,
    replace_chunks,
)
from app.services.chunker import DEFAULT_MAX_TOKENS, DEFAULT_OVERLAP_TOKENS, chunk_pages
from app.services.embedding import count_tokens, embed_passages
from app.services.pdf_extractor import extract_pdf

logger = logging.getLogger(__name__)

MAX_TITLE_LENGTH = 200
_UNSAFE_FILENAME_CHARS = re.compile(r"[\\/\x00-\x1f]")

# A book stuck in `processing` longer than this (e.g. server died mid-request)
# is treated as failed and reprocessed, rather than rejected forever.
STALE_PROCESSING_MINUTES = 15


class BookProcessingError(RuntimeError):
    """Raised when an identical file is already being processed (not stale)."""


def _title_from_filename(filename: str) -> str:
    """Derive a safe title from an uploaded filename: no path, bounded length."""
    name = filename.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
    name = _UNSAFE_FILENAME_CHARS.sub("", name).strip()
    if not name:
        name = "untitled.pdf"
    return name[:MAX_TITLE_LENGTH]


def _is_stale(book: dict) -> bool:
    age = datetime.now(timezone.utc) - book["updated_at"]
    return age.total_seconds() > STALE_PROCESSING_MINUTES * 60


def _get_or_create_book(conn: psycopg.Connection, title: str, sha256: str) -> tuple[dict, bool]:
    """Return (book, already_indexed). Reuses an existing row by sha256 per the
    idempotency rules: `ready` is returned as-is, `processing` is rejected
    unless stale, `failed`/stale-`processing` is reprocessed in place.

    Falls back to a lookup on UniqueViolation so a concurrent duplicate insert
    (same sha256, racing request) resolves to the existing row instead of
    crashing.
    """
    existing = get_book_by_sha256(conn, sha256)
    if existing is not None:
        if existing["status"] == "ready":
            return existing, True
        if existing["status"] == "processing" and not _is_stale(existing):
            raise BookProcessingError("This file is already being processed.")
        return existing, False

    try:
        with conn.transaction():
            book = create_book(conn, title=title, filename=title, sha256=sha256)
        return book, False
    except psycopg.errors.UniqueViolation:
        existing = get_book_by_sha256(conn, sha256)
        if existing is None:
            raise  # pragma: no cover - sha256 must exist right after the violation
        if existing["status"] == "ready":
            return existing, True
        if existing["status"] == "processing" and not _is_stale(existing):
            raise BookProcessingError("This file is already being processed.")
        return existing, False


def ingest_pdf(
    conn: psycopg.Connection, data: bytes, filename: str, settings: Settings
) -> tuple[dict, bool]:
    """Run the full Phase 1 indexing pipeline for one PDF.

    Returns (book, is_duplicate). `is_duplicate` is True when an already-
    `ready` book with the same SHA-256 was returned unchanged instead of
    being reprocessed.

    Validation happens before any `books` row is created, so a rejected PDF
    never creates a record. Re-uploading the same file (by SHA-256) is safe:
    a `failed` or stale `processing` book is reprocessed under the same
    book_id, and a genuinely in-progress upload raises `BookProcessingError`.
    Once a row exists, it always ends up `ready` or `failed` — never left in
    `processing`.
    """
    extracted = extract_pdf(
        data,
        max_bytes=settings.max_upload_mb * 1024 * 1024,
        max_pages=settings.max_pdf_pages,
    )

    sha256 = hashlib.sha256(data).hexdigest()
    title = _title_from_filename(filename)
    book, already_indexed = _get_or_create_book(conn, title=title, sha256=sha256)
    if already_indexed:
        return book, True

    try:
        chunks = chunk_pages(
            extracted.pages,
            max_tokens=DEFAULT_MAX_TOKENS,
            overlap_tokens=DEFAULT_OVERLAP_TOKENS,
            count_tokens=count_tokens,
        )
        vectors = embed_passages([chunk.content for chunk in chunks])
        chunks_with_embeddings = [
            ChunkWithEmbedding(
                chunk_index=chunk.chunk_index,
                page_number=chunk.page_number,
                content=chunk.content,
                embedding=vector,
            )
            for chunk, vector in zip(chunks, vectors, strict=True)
        ]
        replace_chunks(conn, book["id"], chunks_with_embeddings)
    except Exception as exc:
        logger.error("Ingestion failed for book %s: %s", book["id"], type(exc).__name__)
        return mark_failed(conn, book["id"], safe_message="Indexing failed. Please try again."), False

    return mark_ready(conn, book["id"], page_count=extracted.page_count, chunk_count=len(chunks)), False
