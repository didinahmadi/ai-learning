"""Opt-in checks against the real Supabase database configured in api/.env.

Run with:  RUN_SUPABASE_TESTS=1 uv run pytest -m integration
Read-only except for one transaction that is always rolled back.
"""

import os

import psycopg
import pytest

from app.config import Settings
from app.db import check_database, get_connection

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
