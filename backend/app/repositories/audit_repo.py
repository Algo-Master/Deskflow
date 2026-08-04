"""Audit-log table data access — append-only (NFR-04)."""

import sqlite3


def insert(
    conn: sqlite3.Connection,
    *,
    ticket_id: int | None,
    actor_id: str,
    action: str,
    from_value: str | None = None,
    to_value: str | None = None,
    reason: str | None = None,
) -> int:
    """Append one audit_log entry. Returns the new row id.

    `action` must be one of the values enforced by the CHECK constraint
    in database/schema.sql:
        CREATE, ASSIGN, REASSIGN, STATUS_CHANGE, REOPEN, DELETE
    """
    cur = conn.execute(
        """
        INSERT INTO audit_log (
            ticket_id, actor_id, action, from_value, to_value, reason
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (ticket_id, actor_id, action, from_value, to_value, reason),
    )
    return int(cur.lastrowid)


def list_by_ticket(
    conn: sqlite3.Connection, ticket_id: int
) -> list[sqlite3.Row]:
    """All audit entries for a ticket, oldest first."""
    return list(
        conn.execute(
            """
            SELECT * FROM audit_log
             WHERE ticket_id = ?
             ORDER BY created_at ASC, id ASC
            """,
            (ticket_id,),
        )
    )


def list_status_changes_by_ticket(
    conn: sqlite3.Connection, ticket_id: int
) -> list[sqlite3.Row]:
    """Subset used to build the statusHistory field in ticket detail."""
    return list(
        conn.execute(
            """
            SELECT * FROM audit_log
             WHERE ticket_id = ?
               AND action IN ('CREATE', 'STATUS_CHANGE', 'REOPEN')
             ORDER BY created_at ASC, id ASC
            """,
            (ticket_id,),
        )
    )


def find_first_transition_to(
    conn: sqlite3.Connection, ticket_id: int, to_status: str
) -> sqlite3.Row | None:
    """Earliest STATUS_CHANGE entry that landed on `to_status`.

    Used by the employee tracker to find the moment a ticket first
    entered, e.g., "In Progress".
    """
    return conn.execute(
        """
        SELECT * FROM audit_log
         WHERE ticket_id = ?
           AND action = 'STATUS_CHANGE'
           AND to_value = ?
         ORDER BY created_at ASC, id ASC
         LIMIT 1
        """,
        (ticket_id, to_status),
    ).fetchone()
