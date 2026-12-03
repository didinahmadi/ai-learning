"""ingest_pdf tests use a fake connection/repository layer and a fake embedder."""

import logging

import pytest

from app.config import Settings
from app.services import ingestion
from tests.pdf_factory import make_pdf


class FakeConn:
    """Stands in for psycopg.Connection; ingest_pdf never inspects it directly."""


class FakeBooks:
    """In-memory stand-in for app.repositories.books, keyed like the real table."""

    def __init__(self):
        self.books: dict[str, dict] = {}
        self.chunks: dict[str, list] = {}
        self._next_id = 0

    def create_book(self, conn, *, title, filename, sha256):
        self._next_id += 1
        book_id = str(self._next_id)
        book = {
            "id": book_id,
            "title": title,
            "filename": filename,
            "sha256": sha256,
            "status": "processing",
            "page_count": None,
            "chunk_count": 0,
            "error_message": None,
        }
        self.books[book_id] = book
        return dict(book)

    def replace_chunks(self, conn, book_id, chunks_with_embeddings):
        self.chunks[book_id] = list(chunks_with_embeddings)

    def mark_ready(self, conn, book_id, page_count, chunk_count):
        book = self.books[book_id]
        book.update(status="ready", page_count=page_count, chunk_count=chunk_count, error_message=None)
        return dict(book)

    def mark_failed(self, conn, book_id, safe_message):
        book = self.books[book_id]
        book.update(status="failed", error_message=safe_message)
        return dict(book)


@pytest.fixture
def fake_books(monkeypatch) -> FakeBooks:
    fake = FakeBooks()
    monkeypatch.setattr(ingestion, "create_book", fake.create_book)
    monkeypatch.setattr(ingestion, "replace_chunks", fake.replace_chunks)
    monkeypatch.setattr(ingestion, "mark_ready", fake.mark_ready)
    monkeypatch.setattr(ingestion, "mark_failed", fake.mark_failed)
    return fake


@pytest.fixture
def fake_embed(monkeypatch):
    """Cheap stand-in for the real E5 model: one fixed-length vector per text."""

    def fake_embed_passages(texts: list[str]) -> list[list[float]]:
        return [[0.0] * 383 + [1.0] for _ in texts]

    def fake_count_tokens(text: str) -> int:
        return len(text.split())

    monkeypatch.setattr(ingestion, "embed_passages", fake_embed_passages)
    monkeypatch.setattr(ingestion, "count_tokens", fake_count_tokens)


@pytest.fixture
def settings() -> Settings:
    return Settings(_env_file=None, database_url=None)


def test_ingest_pdf_reaches_ready_with_correct_chunk_count(fake_books, fake_embed, settings):
    pdf_bytes = make_pdf(["Fotosintesis adalah proses tumbuhan membuat energi dari cahaya matahari."])

    book = ingestion.ingest_pdf(FakeConn(), pdf_bytes, "biologi.pdf", settings)

    assert book["status"] == "ready"
    assert book["error_message"] is None
    assert book["chunk_count"] == len(fake_books.chunks[book["id"]])
    assert book["chunk_count"] > 0
    assert book["page_count"] == 1


def test_rejected_pdf_creates_no_book_record(fake_books, fake_embed, settings):
    with pytest.raises(Exception):
        ingestion.ingest_pdf(FakeConn(), b"not a pdf", "bad.pdf", settings)

    assert fake_books.books == {}


def test_embedding_failure_marks_book_failed_with_safe_message(fake_books, settings, monkeypatch, caplog):
    def boom(texts):
        raise RuntimeError("secret model internals: /weights/e5-small.bin")

    monkeypatch.setattr(ingestion, "embed_passages", boom)
    monkeypatch.setattr(ingestion, "count_tokens", lambda text: len(text.split()))

    pdf_bytes = make_pdf(["Fotosintesis adalah proses tumbuhan membuat energi dari cahaya matahari."])

    with caplog.at_level(logging.ERROR):
        book = ingestion.ingest_pdf(FakeConn(), pdf_bytes, "biologi.pdf", settings)

    assert book["status"] == "failed"
    assert book["error_message"] == "Indexing failed. Please try again."
    assert "secret model internals" not in book["error_message"]
    assert "secret model internals" not in caplog.text


def test_title_is_derived_from_filename_and_sanitized(fake_books, fake_embed, settings):
    pdf_bytes = make_pdf(["Fotosintesis adalah proses tumbuhan membuat energi dari cahaya matahari."])

    book = ingestion.ingest_pdf(FakeConn(), pdf_bytes, "../../etc/evil name.pdf", settings)

    assert "/" not in book["title"]
    assert book["title"] == "evil name.pdf"
