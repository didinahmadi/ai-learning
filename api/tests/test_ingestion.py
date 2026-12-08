"""ingest_pdf tests use a fake connection/repository layer and a fake embedder."""

import logging
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone

import psycopg
import pytest

from app.config import Settings
from app.services import ingestion
from tests.pdf_factory import make_pdf


class FakeConn:
    """Stands in for psycopg.Connection; ingest_pdf never inspects it directly."""

    @contextmanager
    def transaction(self):
        yield


class FakeBooks:
    """In-memory stand-in for app.repositories.books, keyed like the real table."""

    def __init__(self):
        self.books: dict[str, dict] = {}
        self.chunks: dict[str, list] = {}
        self._next_id = 0
        self.raise_unique_violation_once = False

    def create_book(self, conn, *, title, filename, sha256):
        if self.raise_unique_violation_once:
            self.raise_unique_violation_once = False
            raise psycopg.errors.UniqueViolation("books_sha256_key")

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
            "updated_at": datetime.now(timezone.utc),
        }
        self.books[book_id] = book
        return dict(book)

    def get_book_by_sha256(self, conn, sha256):
        for book in self.books.values():
            if book["sha256"] == sha256:
                return dict(book)
        return None

    def replace_chunks(self, conn, book_id, chunks_with_embeddings):
        self.chunks[book_id] = list(chunks_with_embeddings)

    def mark_ready(self, conn, book_id, page_count, chunk_count):
        book = self.books[book_id]
        book.update(
            status="ready",
            page_count=page_count,
            chunk_count=chunk_count,
            error_message=None,
            updated_at=datetime.now(timezone.utc),
        )
        return dict(book)

    def mark_failed(self, conn, book_id, safe_message):
        book = self.books[book_id]
        book.update(status="failed", error_message=safe_message, updated_at=datetime.now(timezone.utc))
        return dict(book)


@pytest.fixture
def fake_books(monkeypatch) -> FakeBooks:
    fake = FakeBooks()
    monkeypatch.setattr(ingestion, "create_book", fake.create_book)
    monkeypatch.setattr(ingestion, "get_book_by_sha256", fake.get_book_by_sha256)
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

    book, is_duplicate = ingestion.ingest_pdf(FakeConn(), pdf_bytes, "biologi.pdf", settings)

    assert book["status"] == "ready"
    assert book["error_message"] is None
    assert book["chunk_count"] == len(fake_books.chunks[book["id"]])
    assert book["chunk_count"] > 0
    assert book["page_count"] == 1
    assert is_duplicate is False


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
        book, _ = ingestion.ingest_pdf(FakeConn(), pdf_bytes, "biologi.pdf", settings)

    assert book["status"] == "failed"
    assert book["error_message"] == "Indexing failed. Please try again."
    assert "secret model internals" not in book["error_message"]
    assert "secret model internals" not in caplog.text


def test_chunk_storage_failure_marks_book_failed_with_safe_message(fake_books, fake_embed, settings, monkeypatch, caplog):
    """A database failure while persisting chunks (e.g. connection dropped mid-insert)
    must leave the book `failed` with a safe message, never `ready` or `processing`."""

    def boom(conn, book_id, chunks_with_embeddings):
        raise psycopg.OperationalError("connection to server at \"10.0.0.5\" failed: timeout expired")

    monkeypatch.setattr(ingestion, "replace_chunks", boom)

    pdf_bytes = make_pdf(["Fotosintesis adalah proses tumbuhan membuat energi dari cahaya matahari."])

    with caplog.at_level(logging.ERROR):
        book, _ = ingestion.ingest_pdf(FakeConn(), pdf_bytes, "biologi.pdf", settings)

    assert book["status"] == "failed"
    assert book["error_message"] == "Indexing failed. Please try again."
    assert "10.0.0.5" not in book["error_message"]
    assert "10.0.0.5" not in caplog.text


def test_title_is_derived_from_filename_and_sanitized(fake_books, fake_embed, settings):
    pdf_bytes = make_pdf(["Fotosintesis adalah proses tumbuhan membuat energi dari cahaya matahari."])

    book, _ = ingestion.ingest_pdf(FakeConn(), pdf_bytes, "../../etc/evil name.pdf", settings)

    assert "/" not in book["title"]
    assert book["title"] == "evil name.pdf"


def test_duplicate_upload_of_ready_book_is_returned_unchanged(fake_books, fake_embed, settings):
    pdf_bytes = make_pdf(["Fotosintesis adalah proses tumbuhan membuat energi dari cahaya matahari."])

    first, first_duplicate = ingestion.ingest_pdf(FakeConn(), pdf_bytes, "biologi.pdf", settings)
    second, second_duplicate = ingestion.ingest_pdf(FakeConn(), pdf_bytes, "biologi.pdf", settings)

    assert first_duplicate is False
    assert second_duplicate is True
    assert second["id"] == first["id"]
    assert second["chunk_count"] == first["chunk_count"]
    assert len(fake_books.books) == 1
    assert len(fake_books.chunks[first["id"]]) == first["chunk_count"]


def test_retry_after_failure_reprocesses_same_book_without_duplicating_chunks(
    fake_books, settings, monkeypatch
):
    pdf_bytes = make_pdf(["Fotosintesis adalah proses tumbuhan membuat energi dari cahaya matahari."])

    def boom(texts):
        raise RuntimeError("embedding backend unavailable")

    monkeypatch.setattr(ingestion, "embed_passages", boom)
    monkeypatch.setattr(ingestion, "count_tokens", lambda text: len(text.split()))
    failed, _ = ingestion.ingest_pdf(FakeConn(), pdf_bytes, "biologi.pdf", settings)
    assert failed["status"] == "failed"

    def fake_embed_passages(texts):
        return [[0.0] * 383 + [1.0] for _ in texts]

    monkeypatch.setattr(ingestion, "embed_passages", fake_embed_passages)
    retried, retried_duplicate = ingestion.ingest_pdf(FakeConn(), pdf_bytes, "biologi.pdf", settings)

    assert retried_duplicate is False
    assert retried["id"] == failed["id"]
    assert retried["status"] == "ready"
    assert len(fake_books.books) == 1
    assert len(fake_books.chunks[retried["id"]]) == retried["chunk_count"]


def test_concurrent_processing_upload_is_rejected(fake_books, fake_embed, settings):
    pdf_bytes = make_pdf(["Fotosintesis adalah proses tumbuhan membuat energi dari cahaya matahari."])
    sha256 = ingestion.hashlib.sha256(pdf_bytes).hexdigest()
    fake_books.books["1"] = {
        "id": "1",
        "title": "biologi.pdf",
        "filename": "biologi.pdf",
        "sha256": sha256,
        "status": "processing",
        "page_count": None,
        "chunk_count": 0,
        "error_message": None,
        "updated_at": datetime.now(timezone.utc),
    }

    with pytest.raises(ingestion.BookProcessingError):
        ingestion.ingest_pdf(FakeConn(), pdf_bytes, "biologi.pdf", settings)


def test_stale_processing_upload_is_reprocessed(fake_books, fake_embed, settings):
    pdf_bytes = make_pdf(["Fotosintesis adalah proses tumbuhan membuat energi dari cahaya matahari."])
    sha256 = ingestion.hashlib.sha256(pdf_bytes).hexdigest()
    fake_books.books["1"] = {
        "id": "1",
        "title": "biologi.pdf",
        "filename": "biologi.pdf",
        "sha256": sha256,
        "status": "processing",
        "page_count": None,
        "chunk_count": 0,
        "error_message": None,
        "updated_at": datetime.now(timezone.utc) - timedelta(minutes=20),
    }

    book, is_duplicate = ingestion.ingest_pdf(FakeConn(), pdf_bytes, "biologi.pdf", settings)

    assert book["id"] == "1"
    assert book["status"] == "ready"
    assert is_duplicate is False


def test_concurrent_insert_race_resolves_to_existing_book(fake_books, fake_embed, settings, monkeypatch):
    """A UniqueViolation on create_book (two requests racing the same sha256)
    must resolve to the row the other request inserted, not crash."""
    pdf_bytes = make_pdf(["Fotosintesis adalah proses tumbuhan membuat energi dari cahaya matahari."])
    sha256 = ingestion.hashlib.sha256(pdf_bytes).hexdigest()
    fake_books.books["1"] = {
        "id": "1",
        "title": "biologi.pdf",
        "filename": "biologi.pdf",
        "sha256": sha256,
        "status": "ready",
        "page_count": 1,
        "chunk_count": 2,
        "error_message": None,
        "updated_at": datetime.now(timezone.utc),
    }
    # Simulate the race: get_book_by_sha256 initially misses (as if the other
    # request hadn't committed yet), then create_book hits the unique index
    # and the follow-up lookup finds the row the other request inserted.
    original_lookup = fake_books.get_book_by_sha256
    calls = {"n": 0}

    def racy_lookup(conn, sha):
        calls["n"] += 1
        if calls["n"] == 1:
            return None
        return original_lookup(conn, sha)

    monkeypatch.setattr(ingestion, "get_book_by_sha256", racy_lookup)
    fake_books.raise_unique_violation_once = True

    book, is_duplicate = ingestion.ingest_pdf(FakeConn(), pdf_bytes, "biologi.pdf", settings)

    assert book["id"] == "1"
    assert book["status"] == "ready"
    assert book["chunk_count"] == 2
    assert is_duplicate is True
