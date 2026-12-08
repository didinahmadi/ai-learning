"""search_book tests: fake embedding + fake repository, no real database."""

import pytest

from app.services import retriever
from app.services.retriever import BookNotReadyError, search_book

READY_BOOK = {"id": "book-1", "status": "ready"}


def test_search_book_embeds_query_with_query_prefix(monkeypatch):
    seen_queries = []
    monkeypatch.setattr(retriever, "embed_query", lambda text: seen_queries.append(text) or [0.0] * 384)
    monkeypatch.setattr(retriever, "search_chunks", lambda conn, book_id, embedding, top_k: [])

    search_book(conn=None, book=READY_BOOK, query="apa itu fotosintesis", top_k=5)

    assert seen_queries == ["apa itu fotosintesis"]


def test_search_book_scopes_to_the_given_book_id(monkeypatch):
    seen_book_ids = []
    monkeypatch.setattr(retriever, "embed_query", lambda text: [0.0] * 384)

    def fake_search_chunks(conn, book_id, embedding, top_k):
        seen_book_ids.append(book_id)
        return []

    monkeypatch.setattr(retriever, "search_chunks", fake_search_chunks)

    search_book(conn=None, book=READY_BOOK, query="q", top_k=5)

    assert seen_book_ids == ["book-1"]


def test_search_book_returns_results_ordered_by_similarity(monkeypatch):
    monkeypatch.setattr(retriever, "embed_query", lambda text: [0.0] * 384)
    monkeypatch.setattr(
        retriever,
        "search_chunks",
        lambda conn, book_id, embedding, top_k: [
            {
                "chunk_id": "c1",
                "chunk_index": 0,
                "page_number": 1,
                "content": "a",
                "distance": 0.05,
                "similarity": 0.95,
            },
            {
                "chunk_id": "c2",
                "chunk_index": 2,
                "page_number": 2,
                "content": "b",
                "distance": 0.20,
                "similarity": 0.80,
            },
        ],
    )

    results = search_book(conn=None, book=READY_BOOK, query="q", top_k=5)

    assert [r.similarity for r in results] == [0.95, 0.80]
    assert results[0].chunk_id == "c1"
    assert results[0].page_number == 1


@pytest.mark.parametrize("status", ["processing", "failed"])
def test_search_book_rejects_books_that_are_not_ready(monkeypatch, status):
    monkeypatch.setattr(
        retriever,
        "search_chunks",
        lambda conn, book_id, embedding, top_k: (_ for _ in ()).throw(
            AssertionError("should not query chunks for a non-ready book")
        ),
    )

    with pytest.raises(BookNotReadyError):
        search_book(conn=None, book={"id": "book-1", "status": status}, query="q", top_k=5)
