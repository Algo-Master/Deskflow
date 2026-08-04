"""Audit-log service — single entry point for writing audit entries (NFR-04).

Wraps audit_repo so services don't pass magic action strings around. The
action vocabulary here is the same set the schema's CHECK constraint
enforces (database/schema.sql).
"""

import sqlite3

from app.repositories import audit_repo


def log_create(
    conn: sqlite3.Connection, *, ticket_id: int, actor_id: str
) -> None:
    audit_repo.insert(
        conn,
        ticket_id=ticket_id,
        actor_id=actor_id,
        action="CREATE",
        from_value=None,
        to_value="Open",
    )


def log_assign(
    conn: sqlite3.Connection,
    *,
    ticket_id: int,
    actor_id: str,
    agent_id: str,
    previous_agent_id: str | None = None,
) -> None:
    audit_repo.insert(
        conn,
        ticket_id=ticket_id,
        actor_id=actor_id,
        action="ASSIGN",
        from_value=previous_agent_id,
        to_value=agent_id,
    )


def log_reassign(
    conn: sqlite3.Connection,
    *,
    ticket_id: int,
    actor_id: str,
    from_agent: str,
    to_agent: str,
    comment: str,
) -> None:
    audit_repo.insert(
        conn,
        ticket_id=ticket_id,
        actor_id=actor_id,
        action="REASSIGN",
        from_value=from_agent,
        to_value=to_agent,
        reason=comment,
    )


def log_status_change(
    conn: sqlite3.Connection,
    *,
    ticket_id: int,
    actor_id: str,
    from_status: str,
    to_status: str,
) -> None:
    audit_repo.insert(
        conn,
        ticket_id=ticket_id,
        actor_id=actor_id,
        action="STATUS_CHANGE",
        from_value=from_status,
        to_value=to_status,
    )


def log_reopen(
    conn: sqlite3.Connection,
    *,
    ticket_id: int,
    actor_id: str,
    reason: str,
) -> None:
    audit_repo.insert(
        conn,
        ticket_id=ticket_id,
        actor_id=actor_id,
        action="REOPEN",
        from_value="Resolved",
        to_value="Open",
        reason=reason,
    )


def log_delete(
    conn: sqlite3.Connection,
    *,
    ticket_id: int,
    actor_id: str,
    ticket_no: str,
) -> None:
    """Record a DELETE before the ticket row is removed.

    `from_value` keeps the user-facing TKT-XXXX so the entry is still
    meaningful after the FK reference is auto-nulled by
    `ON DELETE SET NULL`.
    """
    audit_repo.insert(
        conn,
        ticket_id=ticket_id,
        actor_id=actor_id,
        action="DELETE",
        from_value=ticket_no,
        to_value=None,
    )
