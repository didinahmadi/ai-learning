"""Orchestrates PDF -> validate -> chunk -> embed -> persist, end to end."""

import hashlib
import logging
import re

import psycopg

from app.config import Settings
from app.repositories.books import ChunkWithEmbedding, create_book, mark_failed, mark_ready, replace_chunks
from app.services.chunker import DEFAULT_MAX_TOKENS, DEFAULT_OVERLAP_TOKENS, chunk_pages
from app.services.embedding import count_tokens, embed_passages
from app.services.pdf_extractor import extract_pdf

logger = logging.getLogger(__name__)

MAX_TITLE_LENGTH = 200
_UNSAFE_FILENAME_CHARS = re.compile(r"[\\/\x00-\x1f]")


def _title_from_filename(filename: str) -> str:
    """Derive a safe title from an uploaded filename: no path, bounded length."""
    name = filename.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
    name = _UNSAFE_FILENAME_CHARS.sub("", name).strip()
    if not name:
        name = "untitled.pdf"
    return name[:MAX_TITLE_LENGTH]


def ingest_pdf(conn: psycopg.Connection, data: bytes, filename: str, settings: Settings) -> dict:
    """Run the full Phase 1 indexing pipeline for one PDF.

    Validation happens before any `books` row is created, so a rejected PDF
    never creates a record. Once a row exists, it always ends up `ready` or
    `failed` — never left in `processing`.
    """
    extracted = extract_pdf(
        data,
        max_bytes=settings.max_upload_mb * 1024 * 1024,
        max_pages=settings.max_pdf_pages,
    )

    sha256 = hashlib.sha256(data).hexdigest()
    title = _title_from_filename(filename)
    book = create_book(conn, title=title, filename=title, sha256=sha256)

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
        return mark_failed(conn, book["id"], safe_message="Indexing failed. Please try again.")

    return mark_ready(conn, book["id"], page_count=extracted.page_count, chunk_count=len(chunks))
