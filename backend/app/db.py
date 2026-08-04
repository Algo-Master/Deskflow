"""SQLite connection helper for DeskFlow.

This module is the single source of truth for opening connections to the
DeskFlow database. On the first connection it auto-bootstraps the schema
(and seed data, if the file is brand new) so the demo runs out of the box.

Keep this module thin — it does only three things:
    1. Resolve the DB / schema / seed file paths.
    2. Open a SQLite connection with FK enforcement + dict-like rows.
    3. Run schema.sql + seed.sql once, when the DB has no tables yet.

Business logic lives in app/services/. SQL queries live in app/repositories/.
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

# Resolve paths relative to the project root (two levels up from this file:
#   backend/app/db.py  ->  backend/app  ->  backend  ->  <project root>).
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_DB_PATH = _PROJECT_ROOT / "database" / "deskflow.db"
_SCHEMA_PATH = _PROJECT_ROOT / "database" / "schema.sql"
_SEED_PATH = _PROJECT_ROOT / "database" / "seed.sql"


def _bootstrap_if_empty(conn: sqlite3.Connection) -> None:
    """Run schema.sql + seed.sql when the database has no tables yet.

    Idempotent: a follow-up call on an already-bootstrapped DB is a no-op.
    Delete the .db file to force a fresh seed.
    """
    table_count = conn.execute(
        "SELECT COUNT(*) FROM sqlite_master WHERE type = 'table'"
    ).fetchone()[0]
    if table_count > 0:
        return

    if _SCHEMA_PATH.exists():
        conn.executescript(_SCHEMA_PATH.read_text(encoding="utf-8"))
    if _SEED_PATH.exists():
        conn.executescript(_SEED_PATH.read_text(encoding="utf-8"))
    conn.commit()


def get_connection() -> sqlite3.Connection:
    """Open a new SQLite connection with FK enforcement and dict-like rows.

    Callers are responsible for closing the connection. Prefer the
    `connection()` context manager below for normal use.

    `check_same_thread=False` is required because FastAPI's dependency
    cleanup for sync generators (our `get_db`) may run the close on a
    different worker thread than the one that opened the connection.
    This is safe in DeskFlow: each request opens its own short-lived
    connection (`get_db` yields then closes), and the SLA scheduler
    uses its own separate connection — no two threads ever touch the
    same connection object concurrently.
    """
    _DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(_DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    # SQLite disables FK enforcement by default; enable it per-connection.
    conn.execute("PRAGMA foreign_keys = ON;")
    _bootstrap_if_empty(conn)
    return conn


@contextmanager
def connection() -> Iterator[sqlite3.Connection]:
    """Context-manager wrapper around `get_connection()`.

    Usage:
        from app.db import connection

        with connection() as conn:
            row = conn.execute("SELECT 1").fetchone()
    """
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()
