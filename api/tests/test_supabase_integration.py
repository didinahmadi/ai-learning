"""Opt-in checks against the real Supabase database configured in api/.env.

Run with:  RUN_SUPABASE_TESTS=1 uv run pytest -m integration
Read-only except for one transaction that is always rolled back.
"""

import os

import psycopg
import pytest

from app.config import Settings
from app.db import check_database, get_connection
from app.repositories.books import (
    ChunkWithEmbedding,
    create_book,
    get_book,
    get_book_by_sha256,
    mark_failed,
    mark_ready,
    replace_chunks,
    search_chunks,
)

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        os.getenv("RUN_SUPABASE_TESTS") != "1",
        reason="set RUN_SUPABASE_TESTS=1 to run against real Supabase",
    ),
]


@pytest.fixture(scope="module")
def settings() -> Settings:
    s = Settings()
    if s.database_url is None:
        pytest.skip("DATABASE_URL not set in api/.env")
    return s


def test_schema_present(settings):
    result = check_database(settings)
    assert result["pgvector_version"] is not None
    assert result["missing_tables"] == []


def test_constraints_and_vector_dimension(settings):
    """Insert-and-rollback: verifies vector(384) and the (book_id, chunk_index) key."""
    vec = "[" + ",".join(["0"] * 383 + ["1"]) + "]"
    with get_connection(settings) as conn:
        with conn.transaction(force_rollback=True):
            book_id = conn.execute(
                "insert into books (title, filename, sha256) values (%s, %s, %s) returning id",
                ("t", "t.pdf", "0" * 64),
            ).fetchone()["id"]
            insert_chunk = (
                "insert into book_chunks (book_id, chunk_index, page_number, content, embedding)"
                " values (%s, 0, 1, 'x', %s::vector)"
            )
            conn.execute(insert_chunk, (book_id, vec))

            with pytest.raises(psycopg.errors.UniqueViolation):
                with conn.transaction():
                    conn.execute(insert_chunk, (book_id, vec))

            with pytest.raises(psycopg.errors.DataException):
                with conn.transaction():
                    conn.execute(
                        "select %s::vector(384)", ("[" + ",".join(["0"] * 383) + "]",)
                    )


def _make_chunks(n: int) -> list[ChunkWithEmbedding]:
    vec = [0.0] * 383 + [1.0]
    return [
        ChunkWithEmbedding(chunk_index=i, page_number=1, content=f"chunk {i}", embedding=vec)
        for i in range(n)
    ]


def test_repository_book_and_chunk_lifecycle(settings):
    """create_book -> replace_chunks (twice, no duplication) -> mark_ready/mark_failed."""
    with get_connection(settings) as conn:
        with conn.transaction(force_rollback=True):
            sha256 = "1" * 64
            book = create_book(conn, title="t", filename="t.pdf", sha256=sha256)
            assert book["status"] == "processing"
            assert get_book_by_sha256(conn, sha256)["id"] == book["id"]
            assert get_book(conn, book["id"])["id"] == book["id"]

            chunks = _make_chunks(3)
            replace_chunks(conn, book["id"], chunks)
            count = conn.execute(
                "select count(*) as n from book_chunks where book_id = %s", (book["id"],)
            ).fetchone()["n"]
            assert count == 3

            # Re-running replace_chunks must not duplicate rows.
            replace_chunks(conn, book["id"], chunks)
            count = conn.execute(
                "select count(*) as n from book_chunks where book_id = %s", (book["id"],)
            ).fetchone()["n"]
            assert count == 3

            ready = mark_ready(conn, book["id"], page_count=1, chunk_count=3)
            assert ready["status"] == "ready"
            assert ready["page_count"] == 1
            assert ready["chunk_count"] == 3

            failed = mark_failed(conn, book["id"], safe_message="scanned PDF, no text")
            assert failed["status"] == "failed"
            assert failed["error_message"] == "scanned PDF, no text"


def test_search_chunks_never_crosses_books(settings):
    """Two books with distinct chunk content: searching book A must never return book B's chunks."""
    with get_connection(settings) as conn:
        with conn.transaction(force_rollback=True):
            book_a = create_book(conn, title="a", filename="a.pdf", sha256="a" * 64)
            book_b = create_book(conn, title="b", filename="b.pdf", sha256="b" * 64)

            # Orthogonal unit vectors: querying with vec_a's own vector should
            # rank book_a's chunk highest and never surface book_b's chunk.
            vec_a = [1.0] + [0.0] * 383
            vec_b = [0.0, 1.0] + [0.0] * 382

            replace_chunks(
                conn,
                book_a["id"],
                [ChunkWithEmbedding(chunk_index=0, page_number=1, content="isi buku A", embedding=vec_a)],
            )
            replace_chunks(
                conn,
                book_b["id"],
                [ChunkWithEmbedding(chunk_index=0, page_number=1, content="isi buku B", embedding=vec_b)],
            )

            results = search_chunks(conn, book_a["id"], vec_a, top_k=20)

            assert len(results) == 1
            assert results[0]["content"] == "isi buku A"
            assert all("buku B" not in r["content"] for r in results)
