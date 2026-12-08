"""Book-scoped semantic search: embed the query, then rank that book's chunks."""

from dataclasses import dataclass

import psycopg

from app.repositories.books import search_chunks
from app.services.embedding import embed_query


class BookNotReadyError(RuntimeError):
    """The book exists but isn't `ready` (still processing, or failed)."""


@dataclass(frozen=True)
class SearchResult:
    chunk_id: str
    chunk_index: int
    page_number: int
    content: str
    distance: float
    similarity: float


def search_book(
    conn: psycopg.Connection, book: dict, query: str, top_k: int
) -> list[SearchResult]:
    """Rank `book`'s chunks by semantic similarity to `query`.

    `book` must already be loaded by the caller (so a missing book is a 404,
    not a search concern) and must be `ready`; anything else raises
    `BookNotReadyError` rather than searching an incomplete or failed index.
    """
    if book["status"] != "ready":
        raise BookNotReadyError(f"Book is '{book['status']}', not 'ready'.")

    embedding = embed_query(query)
    rows = search_chunks(conn, book["id"], embedding, top_k)
    return [
        SearchResult(
            chunk_id=str(row["chunk_id"]),
            chunk_index=row["chunk_index"],
            page_number=row["page_number"],
            content=row["content"],
            distance=row["distance"],
            similarity=row["similarity"],
        )
        for row in rows
    ]
