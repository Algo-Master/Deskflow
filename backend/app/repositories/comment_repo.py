"""Comment table data access — pure SQL, no business logic."""

import sqlite3


def insert(
    conn: sqlite3.Connection,
    ticket_id: int,
    author_id: str,
    body: str,
) -> sqlite3.Row:
    """Append a comment to a ticket. Returns the newly inserted row."""
    cur = conn.execute(
        """
        INSERT INTO comments (ticket_id, author_id, body)
        VALUES (?, ?, ?)
        """,
        (ticket_id, author_id, body),
    )
    new_id = int(cur.lastrowid)
    return conn.execute(
        "SELECT * FROM comments WHERE id = ?", (new_id,)
    ).fetchone()


def list_by_ticket(
    conn: sqlite3.Connection, ticket_id: int
) -> list[sqlite3.Row]:
    """All comments on a ticket, oldest first."""
    return list(
        conn.execute(
            """
            SELECT * FROM comments
             WHERE ticket_id = ?
             ORDER BY created_at ASC, id ASC
            """,
            (ticket_id,),
        )
    )
