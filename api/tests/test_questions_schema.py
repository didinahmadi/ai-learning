"""Opt-in checks for the questions table (sql/002_questions.sql) against real Supabase.

Run with:  RUN_SUPABASE_TESTS=1 uv run pytest -m integration tests/test_questions_schema.py
Read-only except for transactions that are always rolled back.
"""

import os

import psycopg
import pytest

from app.config import Settings
from app.db import get_connection

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        os.getenv("RUN_SUPABASE_TESTS") != "1",
        reason="set RUN_SUPABASE_TESTS=1 to run against real Supabase",
    ),
]

_CHUNK_IDS = ["00000000-0000-0000-0000-000000000001"]


@pytest.fixture(scope="module")
def settings() -> Settings:
    s = Settings()
    if s.database_url is None:
        pytest.skip("DATABASE_URL not set in api/.env")
    return s


def _insert_book(conn, sha256: str) -> str:
    return conn.execute(
        "insert into books (title, filename, sha256) values (%s, %s, %s) returning id",
        ("t", "t.pdf", sha256),
    ).fetchone()["id"]


def _insert_question(
    conn,
    book_id,
    *,
    options='["Jakarta", "Bandung", "Surabaya", "Medan"]',
    correct_option=0,
    difficulty="easy",
    chunk_ids=_CHUNK_IDS,
    pages=(1,),
):
    conn.execute(
        """
        insert into questions
            (book_id, question_text, options, correct_option, explanation,
             difficulty, source_chunk_ids, source_pages, generator_model)
        values
            (%(book_id)s, 'Apa ibu kota Indonesia?', %(options)s::jsonb, %(correct_option)s,
             'Jakarta adalah ibu kota Indonesia.', %(difficulty)s, %(chunk_ids)s, %(pages)s,
             'gemini-flash-lite-3.5')
        """,
        {
            "book_id": book_id,
            "options": options,
            "correct_option": correct_option,
            "difficulty": difficulty,
            "chunk_ids": list(chunk_ids),
            "pages": list(pages),
        },
    )


def test_valid_question_insert_and_defaults(settings):
    with get_connection(settings) as conn:
        with conn.transaction(force_rollback=True):
            book_id = _insert_book(conn, "2" * 64)
            _insert_question(conn, book_id)
            row = conn.execute(
                "select status, correct_option from questions where book_id = %s", (book_id,)
            ).fetchone()
            assert row["status"] == "draft"
            assert row["correct_option"] == 0


@pytest.mark.parametrize(
    "kwargs",
    [
        {"correct_option": -1},
        {"correct_option": 4},
        {"difficulty": "impossible"},
        {"options": '["a", "b", "c"]'},
        {"chunk_ids": []},
        {"pages": []},
    ],
)
def test_invalid_values_rejected(settings, kwargs):
    with get_connection(settings) as conn:
        with conn.transaction(force_rollback=True):
            book_id = _insert_book(conn, "3" * 64)
            with pytest.raises(psycopg.errors.CheckViolation):
                with conn.transaction():
                    _insert_question(conn, book_id, **kwargs)


def test_invalid_status_rejected(settings):
    with get_connection(settings) as conn:
        with conn.transaction(force_rollback=True):
            book_id = _insert_book(conn, "4" * 64)
            _insert_question(conn, book_id)
            with pytest.raises(psycopg.errors.CheckViolation):
                with conn.transaction():
                    conn.execute(
                        "update questions set status = 'bogus' where book_id = %s", (book_id,)
                    )


def test_deleting_book_cascades_to_questions(settings):
    with get_connection(settings) as conn:
        with conn.transaction(force_rollback=True):
            book_id = _insert_book(conn, "5" * 64)
            _insert_question(conn, book_id)
            conn.execute("delete from books where id = %s", (book_id,))
            count = conn.execute(
                "select count(*) as n from questions where book_id = %s", (book_id,)
            ).fetchone()["n"]
            assert count == 0
