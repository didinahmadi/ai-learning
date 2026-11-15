"""PostgreSQL (Supabase) access. Routes never build SQL or connections directly."""

import logging
from collections.abc import Iterator
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row

from app.config import Settings

logger = logging.getLogger(__name__)

EXPECTED_TABLES = ("books", "book_chunks")


class DatabaseNotConfiguredError(RuntimeError):
    """DATABASE_URL is missing."""


class DatabaseUnavailableError(RuntimeError):
    """Connecting to or querying the database failed. Message is safe to display."""


@contextmanager
def get_connection(settings: Settings) -> Iterator[psycopg.Connection]:
    """Open a short-lived connection; commits on success, rolls back on error.

    One connection per request is fine for a single-user local POC. A pool
    (psycopg_pool) can be added if measurements show connection overhead matters.
    """
    if settings.database_url is None:
        raise DatabaseNotConfiguredError("DATABASE_URL is not set")
    try:
        conn = psycopg.connect(
            settings.database_url.get_secret_value(),
            connect_timeout=10,
            row_factory=dict_row,
            # Disable server-side prepared statements so the same code also works
            # through Supabase's transaction pooler (PgBouncer, port 6543).
            prepare_threshold=None,
        )
    except psycopg.Error as exc:
        # Log only the error class: driver messages can include host/user details.
        logger.error("Database connection failed: %s", type(exc).__name__)
        raise DatabaseUnavailableError("Could not connect to the database") from exc

    with conn:
        yield conn


def check_database(settings: Settings) -> dict:
    """Verify connectivity, the pgvector extension and the Phase 1 tables."""
    with get_connection(settings) as conn:
        try:
            ext = conn.execute(
                "select extversion from pg_extension where extname = %s", ("vector",)
            ).fetchone()
            tables = conn.execute(
                """
                select table_name from information_schema.tables
                where table_schema = 'public' and table_name = any(%s)
                """,
                (list(EXPECTED_TABLES),),
            ).fetchall()
        except psycopg.Error as exc:
            logger.error("Database health query failed: %s", type(exc).__name__)
            raise DatabaseUnavailableError("Database query failed") from exc

    found = {row["table_name"] for row in tables}
    return {
        "pgvector_version": ext["extversion"] if ext else None,
        "missing_tables": [t for t in EXPECTED_TABLES if t not in found],
    }
