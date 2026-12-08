"""Route-level tests for POST /books/upload and GET /books/{book_id}.

ingest_pdf itself is covered by test_ingestion.py; here it's monkeypatched so
these tests never touch the real database or embedding model.
"""

from contextlib import contextmanager
from datetime import datetime, timezone

import pytest

from app.db import DatabaseNotConfiguredError, DatabaseUnavailableError
from app.services.ingestion import BookProcessingError
from app.services.pdf_extractor import PdfValidationError
from app.services.retriever import BookNotReadyError, SearchResult
from tests.pdf_factory import make_pdf

class FakeConn:
    """Stands in for psycopg.Connection where ingest_pdf uses conn.transaction()."""

    @contextmanager
    def transaction(self):
        yield


READY_BOOK = {
    "id": "cc0f70b5-49fb-4871-915e-9bfbfd674028",
    "title": "biologi.pdf",
    "status": "ready",
    "page_count": 1,
    "chunk_count": 3,
    "error_message": None,
}


@contextmanager
def _fake_get_connection(settings):
    yield FakeConn()


def _patch_connection(monkeypatch):
    monkeypatch.setattr("app.routes.books.get_connection", _fake_get_connection)


def _upload(client, *, filename="book.pdf", content=b"%PDF-1.4 fake", content_type="application/pdf"):
    return client.post("/books/upload", files={"file": (filename, content, content_type)})


def test_upload_success_returns_201_with_book(client, monkeypatch):
    _patch_connection(monkeypatch)
    monkeypatch.setattr("app.routes.books.ingest_pdf", lambda conn, data, filename, settings: (READY_BOOK, False))

    response = _upload(client)

    assert response.status_code == 201
    assert response.json() == READY_BOOK


def test_upload_duplicate_returns_200(client, monkeypatch):
    _patch_connection(monkeypatch)
    monkeypatch.setattr("app.routes.books.ingest_pdf", lambda conn, data, filename, settings: (READY_BOOK, True))

    response = _upload(client)

    assert response.status_code == 200
    assert response.json() == READY_BOOK


@pytest.mark.parametrize(
    ("code", "expected_status"),
    [
        ("file_too_large", 413),
        ("not_pdf", 415),
        ("empty_file", 422),
        ("invalid_pdf", 422),
        ("encrypted_pdf", 422),
        ("no_pages", 422),
        ("too_many_pages", 422),
        ("no_extractable_text", 422),
        ("page_extraction_failed", 422),
    ],
)
def test_upload_validation_errors_map_to_expected_status(client, monkeypatch, code, expected_status):
    _patch_connection(monkeypatch)

    def raise_validation_error(conn, data, filename, settings):
        raise PdfValidationError(code, "rejected")

    monkeypatch.setattr("app.routes.books.ingest_pdf", raise_validation_error)

    response = _upload(client)

    assert response.status_code == expected_status
    assert response.json()["detail"]["code"] == code


def test_upload_already_processing_returns_409(client, monkeypatch):
    _patch_connection(monkeypatch)

    def raise_processing_error(conn, data, filename, settings):
        raise BookProcessingError("This file is already being processed.")

    monkeypatch.setattr("app.routes.books.ingest_pdf", raise_processing_error)

    response = _upload(client)

    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "already_processing"


def test_upload_database_not_configured_returns_503(client, monkeypatch):
    @contextmanager
    def raise_not_configured(settings):
        raise DatabaseNotConfiguredError("DATABASE_URL is not set")
        yield  # pragma: no cover - unreachable, keeps this a generator function

    monkeypatch.setattr("app.routes.books.get_connection", raise_not_configured)

    response = _upload(client)

    assert response.status_code == 503
    assert response.json()["detail"]["code"] == "database_unavailable"


def test_upload_database_unavailable_returns_503(client, monkeypatch):
    @contextmanager
    def raise_unavailable(settings):
        raise DatabaseUnavailableError("Could not connect to the database")
        yield  # pragma: no cover - unreachable, keeps this a generator function

    monkeypatch.setattr("app.routes.books.get_connection", raise_unavailable)

    response = _upload(client)

    assert response.status_code == 503
    assert response.json()["detail"]["code"] == "database_unavailable"


def test_upload_database_unavailable_never_runs_ingestion_or_leaves_a_book_record(client, monkeypatch):
    """The connection fails before any book row can be created, so no book is
    ever left `ready` or `processing` when the database was unreachable."""

    @contextmanager
    def raise_unavailable(settings):
        raise DatabaseUnavailableError("Could not connect to the database")
        yield  # pragma: no cover - unreachable, keeps this a generator function

    monkeypatch.setattr("app.routes.books.get_connection", raise_unavailable)

    def fail_if_called(conn, data, filename, settings):
        raise AssertionError("ingest_pdf should not run when the database is unavailable")

    monkeypatch.setattr("app.routes.books.ingest_pdf", fail_if_called)

    response = _upload(client)

    assert response.status_code == 503


@pytest.mark.parametrize(
    ("endpoint_call", "monkeypatch_target"),
    [
        (lambda client: _upload(client), "app.routes.books.get_connection"),
        (lambda client: client.get(f"/books/{DETAIL_BOOK['id']}"), "app.routes.books.get_connection"),
        (lambda client: _search(client, DETAIL_BOOK["id"]), "app.routes.books.get_connection"),
    ],
)
def test_database_unavailable_error_shape_is_uniform_across_endpoints(client, monkeypatch, endpoint_call, monkeypatch_target):
    """Every endpoint reports a database outage the same way: 503 with a
    {"code": "database_unavailable", "message": ...} body, never driver
    internals (connection string, host, credentials)."""

    @contextmanager
    def raise_unavailable(settings):
        raise DatabaseUnavailableError("Could not connect to the database")
        yield  # pragma: no cover - unreachable, keeps this a generator function

    monkeypatch.setattr(monkeypatch_target, raise_unavailable)

    response = endpoint_call(client)

    assert response.status_code == 503
    detail = response.json()["detail"]
    assert detail == {"code": "database_unavailable", "message": "Could not connect to the database"}
    for secret_marker in ("postgresql://", "password", "sslmode"):
        assert secret_marker not in response.text


def test_upload_oversized_file_rejected_without_buffering_whole_body(client, settings, monkeypatch):
    """A file larger than the limit is rejected mid-stream, before ingest_pdf runs."""
    _patch_connection(monkeypatch)

    def fail_if_called(conn, data, filename, settings):
        raise AssertionError("ingest_pdf should not run for an oversized upload")

    monkeypatch.setattr("app.routes.books.ingest_pdf", fail_if_called)

    oversized = b"%" * (settings.max_upload_mb * 1024 * 1024 + 1)
    response = _upload(client, content=oversized)

    assert response.status_code == 413
    assert response.json()["detail"]["code"] == "file_too_large"


def test_upload_real_pdf_end_to_end_with_fake_embedding(client, monkeypatch):
    """Exercises the route against a real PDF through the real ingest_pdf,
    with only the database and embedding model faked out."""
    _patch_connection(monkeypatch)
    monkeypatch.setattr(
        "app.services.ingestion.embed_passages",
        lambda texts: [[0.0] * 383 + [1.0] for _ in texts],
    )
    monkeypatch.setattr("app.services.ingestion.count_tokens", lambda text: len(text.split()))

    created: dict = {}

    def fake_create_book(conn, *, title, filename, sha256):
        created.update(
            id="cc0f70b5-49fb-4871-915e-9bfbfd674028",
            title=title,
            filename=filename,
            sha256=sha256,
            status="processing",
            page_count=None,
            chunk_count=0,
            error_message=None,
        )
        import datetime

        created["updated_at"] = datetime.datetime.now(datetime.timezone.utc)
        return dict(created)

    monkeypatch.setattr("app.services.ingestion.get_book_by_sha256", lambda conn, sha256: None)
    monkeypatch.setattr("app.services.ingestion.create_book", fake_create_book)
    monkeypatch.setattr("app.services.ingestion.replace_chunks", lambda conn, book_id, chunks: None)

    def fake_mark_ready(conn, book_id, page_count, chunk_count):
        created.update(status="ready", page_count=page_count, chunk_count=chunk_count, error_message=None)
        return dict(created)

    monkeypatch.setattr("app.services.ingestion.mark_ready", fake_mark_ready)

    pdf_bytes = make_pdf(["Fotosintesis adalah proses tumbuhan membuat energi dari cahaya matahari."])
    response = _upload(client, filename="biologi.pdf", content=pdf_bytes)

    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "ready"
    assert body["chunk_count"] > 0
    assert body["page_count"] == 1


DETAIL_BOOK = {
    "id": "cc0f70b5-49fb-4871-915e-9bfbfd674028",
    "title": "biologi.pdf",
    "filename": "biologi.pdf",
    "status": "ready",
    "page_count": 3,
    "chunk_count": 7,
    "error_message": None,
    "created_at": datetime.now(timezone.utc),
    "updated_at": datetime.now(timezone.utc),
}


def test_get_book_detail_found_returns_200(client, monkeypatch):
    _patch_connection(monkeypatch)
    monkeypatch.setattr("app.routes.books.get_book", lambda conn, book_id: dict(DETAIL_BOOK))

    response = client.get(f"/books/{DETAIL_BOOK['id']}")

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == DETAIL_BOOK["id"]
    assert body["filename"] == "biologi.pdf"
    assert body["chunk_count"] == 7


def test_get_book_detail_not_found_returns_404(client, monkeypatch):
    _patch_connection(monkeypatch)
    monkeypatch.setattr("app.routes.books.get_book", lambda conn, book_id: None)

    response = client.get(f"/books/{DETAIL_BOOK['id']}")

    assert response.status_code == 404
    assert response.json()["detail"]["code"] == "book_not_found"


def test_get_book_detail_invalid_uuid_returns_422(client, monkeypatch):
    _patch_connection(monkeypatch)
    monkeypatch.setattr(
        "app.routes.books.get_book",
        lambda conn, book_id: (_ for _ in ()).throw(AssertionError("should not be called")),
    )

    response = client.get("/books/not-a-uuid")

    assert response.status_code == 422


def test_get_book_detail_database_unavailable_returns_503(client, monkeypatch):
    @contextmanager
    def raise_unavailable(settings):
        raise DatabaseUnavailableError("Could not connect to the database")
        yield  # pragma: no cover - unreachable, keeps this a generator function

    monkeypatch.setattr("app.routes.books.get_connection", raise_unavailable)

    response = client.get(f"/books/{DETAIL_BOOK['id']}")

    assert response.status_code == 503
    assert response.json()["detail"]["code"] == "database_unavailable"


def _search(client, book_id, query="apa itu fotosintesis", top_k=5):
    return client.post(f"/books/{book_id}/search", json={"query": query, "top_k": top_k})


def test_search_success_returns_ranked_results(client, monkeypatch):
    _patch_connection(monkeypatch)
    monkeypatch.setattr("app.routes.books.get_book", lambda conn, book_id: dict(DETAIL_BOOK))
    monkeypatch.setattr(
        "app.routes.books.search_book",
        lambda conn, book, query, top_k: [
            SearchResult(
                chunk_id="11111111-1111-1111-1111-111111111111",
                chunk_index=0,
                page_number=1,
                content="Fotosintesis...",
                distance=0.1,
                similarity=0.9,
            ),
            SearchResult(
                chunk_id="22222222-2222-2222-2222-222222222222",
                chunk_index=1,
                page_number=2,
                content="Klorofil...",
                distance=0.3,
                similarity=0.7,
            ),
        ],
    )

    response = _search(client, DETAIL_BOOK["id"])

    assert response.status_code == 200
    body = response.json()
    assert body["book_id"] == DETAIL_BOOK["id"]
    assert len(body["results"]) == 2
    assert body["results"][0]["similarity"] == 0.9
    assert body["results"][0]["page_number"] == 1


def test_search_book_not_found_returns_404(client, monkeypatch):
    _patch_connection(monkeypatch)
    monkeypatch.setattr("app.routes.books.get_book", lambda conn, book_id: None)

    response = _search(client, DETAIL_BOOK["id"])

    assert response.status_code == 404
    assert response.json()["detail"]["code"] == "book_not_found"


def test_search_book_not_ready_returns_409(client, monkeypatch):
    _patch_connection(monkeypatch)
    monkeypatch.setattr("app.routes.books.get_book", lambda conn, book_id: dict(DETAIL_BOOK, status="processing"))

    def raise_not_ready(conn, book, query, top_k):
        raise BookNotReadyError("Book is 'processing', not 'ready'.")

    monkeypatch.setattr("app.routes.books.search_book", raise_not_ready)

    response = _search(client, DETAIL_BOOK["id"])

    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "book_not_ready"


def test_search_database_unavailable_returns_503(client, monkeypatch):
    @contextmanager
    def raise_unavailable(settings):
        raise DatabaseUnavailableError("Could not connect to the database")
        yield  # pragma: no cover - unreachable, keeps this a generator function

    monkeypatch.setattr("app.routes.books.get_connection", raise_unavailable)

    response = _search(client, DETAIL_BOOK["id"])

    assert response.status_code == 503
    assert response.json()["detail"]["code"] == "database_unavailable"


@pytest.mark.parametrize(
    "bad_body",
    [
        {"query": ""},
        {"query": "   "},
        {"query": "ok", "top_k": 0},
        {"query": "ok", "top_k": 21},
        {"query": "x" * 501},
    ],
)
def test_search_invalid_request_returns_422(client, monkeypatch, bad_body):
    _patch_connection(monkeypatch)
    monkeypatch.setattr(
        "app.routes.books.get_book",
        lambda conn, book_id: (_ for _ in ()).throw(AssertionError("should not be called")),
    )

    response = client.post(f"/books/{DETAIL_BOOK['id']}/search", json=bad_body)

    assert response.status_code == 422


def test_get_book_detail_error_message_is_safe(client, monkeypatch):
    """error_message must reflect exactly what's stored (a safe message), never a stack trace."""
    _patch_connection(monkeypatch)
    failed_book = dict(DETAIL_BOOK, status="failed", error_message="Indexing failed. Please try again.")
    monkeypatch.setattr("app.routes.books.get_book", lambda conn, book_id: failed_book)

    response = client.get(f"/books/{DETAIL_BOOK['id']}")

    assert response.status_code == 200
    assert response.json()["error_message"] == "Indexing failed. Please try again."


@pytest.mark.parametrize(
    ("endpoint_call", "expected_status", "expected_code"),
    [
        (lambda client, monkeypatch: _expect_book_not_found_on_get(client, monkeypatch), 404, "book_not_found"),
        (lambda client, monkeypatch: _expect_book_not_found_on_search(client, monkeypatch), 404, "book_not_found"),
        (lambda client, monkeypatch: _expect_not_ready_on_search(client, monkeypatch), 409, "book_not_ready"),
        (lambda client, monkeypatch: _expect_already_processing_on_upload(client, monkeypatch), 409, "already_processing"),
    ],
)
def test_domain_error_shape_is_uniform_across_endpoints(client, monkeypatch, endpoint_call, expected_status, expected_code):
    """Every domain error (not found, not ready, already processing, ...) uses
    the same {"code": ..., "message": ...} shape, regardless of endpoint."""
    response = endpoint_call(client, monkeypatch)

    assert response.status_code == expected_status
    detail = response.json()["detail"]
    assert set(detail.keys()) == {"code", "message"}
    assert detail["code"] == expected_code
    assert isinstance(detail["message"], str) and detail["message"]


def _expect_book_not_found_on_get(client, monkeypatch):
    _patch_connection(monkeypatch)
    monkeypatch.setattr("app.routes.books.get_book", lambda conn, book_id: None)
    return client.get(f"/books/{DETAIL_BOOK['id']}")


def _expect_book_not_found_on_search(client, monkeypatch):
    _patch_connection(monkeypatch)
    monkeypatch.setattr("app.routes.books.get_book", lambda conn, book_id: None)
    return _search(client, DETAIL_BOOK["id"])


def _expect_not_ready_on_search(client, monkeypatch):
    _patch_connection(monkeypatch)
    monkeypatch.setattr("app.routes.books.get_book", lambda conn, book_id: dict(DETAIL_BOOK, status="processing"))

    def raise_not_ready(conn, book, query, top_k):
        raise BookNotReadyError("Book is 'processing', not 'ready'.")

    monkeypatch.setattr("app.routes.books.search_book", raise_not_ready)
    return _search(client, DETAIL_BOOK["id"])


def _expect_already_processing_on_upload(client, monkeypatch):
    _patch_connection(monkeypatch)

    def raise_processing_error(conn, data, filename, settings):
        raise BookProcessingError("This file is already being processed.")

    monkeypatch.setattr("app.routes.books.ingest_pdf", raise_processing_error)
    return _upload(client)
