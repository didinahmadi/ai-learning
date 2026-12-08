"""Parameterized SQL for `books` and `book_chunks`. Routes/services never write SQL."""

from dataclasses import dataclass

import psycopg


@dataclass(frozen=True)
class ChunkWithEmbedding:
    chunk_index: int
    page_number: int
    content: str
    embedding: list[float]


def _vector_literal(embedding: list[float]) -> str:
    """Format a vector as the pgvector text literal, e.g. '[0.1,0.2,...]'."""
    return "[" + ",".join(repr(value) for value in embedding) + "]"


def get_book_by_sha256(conn: psycopg.Connection, sha256: str) -> dict | None:
    return conn.execute(
        "select * from books where sha256 = %s", (sha256,)
    ).fetchone()


def get_book(conn: psycopg.Connection, book_id: str) -> dict | None:
    return conn.execute(
        "select * from books where id = %s", (book_id,)
    ).fetchone()


def create_book(conn: psycopg.Connection, title: str, filename: str, sha256: str) -> dict:
    """Insert a new book row with status 'processing' (the column default)."""
    return conn.execute(
        """
        insert into books (title, filename, sha256)
        values (%s, %s, %s)
        returning *
        """,
        (title, filename, sha256),
    ).fetchone()


def replace_chunks(
    conn: psycopg.Connection,
    book_id: str,
    chunks_with_embeddings: list[ChunkWithEmbedding],
) -> None:
    """Replace all chunks for `book_id` in one transaction (delete-then-insert).

    Safe to re-run: a retry deletes whatever the previous attempt inserted
    before inserting the new set, so chunks are never duplicated.
    """
    with conn.transaction():
        conn.execute("delete from book_chunks where book_id = %s", (book_id,))
        for chunk in chunks_with_embeddings:
            conn.execute(
                """
                insert into book_chunks (book_id, chunk_index, page_number, content, embedding)
                values (%s, %s, %s, %s, %s::vector)
                """,
                (
                    book_id,
                    chunk.chunk_index,
                    chunk.page_number,
                    chunk.content,
                    _vector_literal(chunk.embedding),
                ),
            )


def search_chunks(
    conn: psycopg.Connection, book_id: str, query_embedding: list[float], top_k: int
) -> list[dict]:
    """Return the `top_k` chunks of `book_id` closest to `query_embedding`.

    `distance` is pgvector's cosine distance (`<=>`): 0 = identical, 2 =
    opposite. `similarity = 1 - distance` is provided alongside it so a
    higher value always means more relevant. Both are search diagnostics,
    not evidence of answer correctness. Scoped to `book_id` so results
    never cross books.
    """
    return conn.execute(
        """
        select
            id as chunk_id,
            chunk_index,
            page_number,
            content,
            embedding <=> %s::vector as distance,
            1 - (embedding <=> %s::vector) as similarity
        from book_chunks
        where book_id = %s
        order by embedding <=> %s::vector
        limit %s
        """,
        (
            _vector_literal(query_embedding),
            _vector_literal(query_embedding),
            book_id,
            _vector_literal(query_embedding),
            top_k,
        ),
    ).fetchall()


def mark_ready(conn: psycopg.Connection, book_id: str, page_count: int, chunk_count: int) -> dict:
    return conn.execute(
        """
        update books
        set status = 'ready', page_count = %s, chunk_count = %s, error_message = null
        where id = %s
        returning *
        """,
        (page_count, chunk_count, book_id),
    ).fetchone()


def mark_failed(conn: psycopg.Connection, book_id: str, safe_message: str) -> dict:
    return conn.execute(
        """
        update books
        set status = 'failed', error_message = %s
        where id = %s
        returning *
        """,
        (safe_message, book_id),
    ).fetchone()
