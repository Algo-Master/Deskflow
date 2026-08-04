"""Ticket table data access — pure SQL, no business logic.

Service callers compose these primitives into business workflows. SQL
strings are static (no f-string interpolation of user input) and all
parameters are passed positionally via `?` placeholders.
"""

import sqlite3
from typing import Any


# ---------------------------------------------------------------------------
# Reads
# ---------------------------------------------------------------------------


def find_by_id(
    conn: sqlite3.Connection, ticket_id: int
) -> sqlite3.Row | None:
    return conn.execute(
        "SELECT * FROM tickets WHERE id = ?", (ticket_id,)
    ).fetchone()


def _scope_and_filters(
    *,
    raised_by: str | None,
    assigned_to: str | None,
    include_unassigned_pool: bool,
    status: str | None,
    category: str | None,
    priority: str | None,
    sla_breach: bool | None,
    unassigned_only: bool | None,
) -> tuple[list[str], list[Any]]:
    """Build WHERE fragments + bind params from the supplied filters.

    Role scope is encoded by `raised_by` (employee) or `assigned_to`
    (agent — optionally widened to include the unassigned pool).
    Admins pass neither.
    """
    where: list[str] = []
    params: list[Any] = []

    if raised_by is not None:
        where.append("raised_by = ?")
        params.append(raised_by)
    elif assigned_to is not None:
        if include_unassigned_pool:
            where.append("(assigned_to = ? OR assigned_to IS NULL)")
        else:
            where.append("assigned_to = ?")
        params.append(assigned_to)

    if status is not None:
        where.append("status = ?")
        params.append(status)
    if category is not None:
        where.append("category = ?")
        params.append(category)
    if priority is not None:
        where.append("priority = ?")
        params.append(priority)
    if sla_breach is not None:
        where.append("sla_breached = ?")
        params.append(1 if sla_breach else 0)
    if unassigned_only:
        where.append("assigned_to IS NULL")

    return where, params


def list_with_filters(
    conn: sqlite3.Connection,
    *,
    raised_by: str | None = None,
    assigned_to: str | None = None,
    include_unassigned_pool: bool = False,
    status: str | None = None,
    category: str | None = None,
    priority: str | None = None,
    sla_breach: bool | None = None,
    unassigned_only: bool | None = None,
    limit: int = 20,
    offset: int = 0,
) -> list[sqlite3.Row]:
    where, params = _scope_and_filters(
        raised_by=raised_by,
        assigned_to=assigned_to,
        include_unassigned_pool=include_unassigned_pool,
        status=status,
        category=category,
        priority=priority,
        sla_breach=sla_breach,
        unassigned_only=unassigned_only,
    )
    sql = "SELECT * FROM tickets"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY id DESC LIMIT ? OFFSET ?"
    return list(conn.execute(sql, [*params, limit, offset]))


def count_with_filters(
    conn: sqlite3.Connection,
    *,
    raised_by: str | None = None,
    assigned_to: str | None = None,
    include_unassigned_pool: bool = False,
    status: str | None = None,
    category: str | None = None,
    priority: str | None = None,
    sla_breach: bool | None = None,
    unassigned_only: bool | None = None,
) -> int:
    where, params = _scope_and_filters(
        raised_by=raised_by,
        assigned_to=assigned_to,
        include_unassigned_pool=include_unassigned_pool,
        status=status,
        category=category,
        priority=priority,
        sla_breach=sla_breach,
        unassigned_only=unassigned_only,
    )
    sql = "SELECT COUNT(*) FROM tickets"
    if where:
        sql += " WHERE " + " AND ".join(where)
    return conn.execute(sql, params).fetchone()[0]


# ---------------------------------------------------------------------------
# Writes
# ---------------------------------------------------------------------------


def insert(
    conn: sqlite3.Connection,
    *,
    raised_by: str,
    title: str,
    description: str,
    category: str,
    priority: str,
    notes: str | None,
    sla_target_iso: str,
) -> int:
    """Insert a ticket in initial state (status=Open, unassigned).

    Returns the new INTEGER id. The user-facing TKT-XXXX number is
    formatted from this id in the service layer (`TKT-{id:04d}`).
    """
    cur = conn.execute(
        """
        INSERT INTO tickets (
            raised_by, title, description, category, priority,
            notes, sla_target, status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, 'Open')
        """,
        (raised_by, title, description, category, priority, notes, sla_target_iso),
    )
    return int(cur.lastrowid)


def assign(conn: sqlite3.Connection, ticket_id: int, agent_id: str) -> bool:
    """Admin-style assignment — overwrites any existing assignee."""
    cur = conn.execute(
        """
        UPDATE tickets
           SET assigned_to = ?,
               updated_at  = datetime('now')
         WHERE id = ?
        """,
        (agent_id, ticket_id),
    )
    return cur.rowcount > 0


def assign_if_unassigned(
    conn: sqlite3.Connection, ticket_id: int, agent_id: str
) -> bool:
    """Atomic self-assign. Returns True if claim succeeded, False if the
    ticket was already taken by another agent (race condition)."""
    cur = conn.execute(
        """
        UPDATE tickets
           SET assigned_to = ?,
               updated_at  = datetime('now')
         WHERE id = ?
           AND assigned_to IS NULL
        """,
        (agent_id, ticket_id),
    )
    return cur.rowcount > 0


def reassign(
    conn: sqlite3.Connection, ticket_id: int, new_agent_id: str
) -> bool:
    """Reassign a ticket from its current agent to another. The reason/
    comment is stored separately in audit_log by the service layer."""
    cur = conn.execute(
        """
        UPDATE tickets
           SET assigned_to = ?,
               updated_at  = datetime('now')
         WHERE id = ?
        """,
        (new_agent_id, ticket_id),
    )
    return cur.rowcount > 0


def transition_to_in_progress(
    conn: sqlite3.Connection, ticket_id: int
) -> bool:
    cur = conn.execute(
        """
        UPDATE tickets
           SET status     = 'In Progress',
               updated_at = datetime('now')
         WHERE id = ?
        """,
        (ticket_id,),
    )
    return cur.rowcount > 0


def transition_to_resolved(
    conn: sqlite3.Connection, ticket_id: int, resolution_note: str
) -> bool:
    cur = conn.execute(
        """
        UPDATE tickets
           SET status          = 'Resolved',
               resolution_note = ?,
               resolved_at     = datetime('now'),
               updated_at      = datetime('now')
         WHERE id = ?
        """,
        (resolution_note, ticket_id),
    )
    return cur.rowcount > 0


def transition_to_reopened(
    conn: sqlite3.Connection, ticket_id: int
) -> bool:
    """Reset a Resolved ticket back to Open and clear resolved_at."""
    cur = conn.execute(
        """
        UPDATE tickets
           SET status      = 'Open',
               resolved_at = NULL,
               updated_at  = datetime('now')
         WHERE id = ?
        """,
        (ticket_id,),
    )
    return cur.rowcount > 0


def transition_to_closed(
    conn: sqlite3.Connection, ticket_id: int
) -> bool:
    cur = conn.execute(
        """
        UPDATE tickets
           SET status     = 'Closed',
               closed_at  = datetime('now'),
               updated_at = datetime('now')
         WHERE id = ?
        """,
        (ticket_id,),
    )
    return cur.rowcount > 0


def delete(conn: sqlite3.Connection, ticket_id: int) -> bool:
    """Permanently remove a ticket (and cascade its comments).

    audit_log entries are preserved via ON DELETE SET NULL on the FK.
    """
    cur = conn.execute("DELETE FROM tickets WHERE id = ?", (ticket_id,))
    return cur.rowcount > 0


# ---------------------------------------------------------------------------
# SLA scheduler queries (Phase 5)
# ---------------------------------------------------------------------------


def mark_overdue_as_breached(conn: sqlite3.Connection) -> int:
    """Flag every still-open ticket whose SLA target has passed.

    Once flagged the row stays flagged forever (BR-SLA-04 permanence).
    Returns the number of rows newly marked, for logging.
    """
    cur = conn.execute(
        """
        UPDATE tickets
           SET sla_breached = 1,
               updated_at   = datetime('now')
         WHERE sla_breached = 0
           AND status IN ('Open', 'In Progress')
           AND sla_target < datetime('now')
        """
    )
    return cur.rowcount


def auto_close_resolved_older_than(
    conn: sqlite3.Connection, *, hours: int
) -> int:
    """Auto-close tickets that have been Resolved for more than `hours`.

    Implements BR-TR-07. The `-N hours` modifier is supplied as a bind
    parameter so this stays static SQL.
    """
    cur = conn.execute(
        """
        UPDATE tickets
           SET status     = 'Closed',
               closed_at  = datetime('now'),
               updated_at = datetime('now')
         WHERE status = 'Resolved'
           AND resolved_at IS NOT NULL
           AND resolved_at < datetime('now', ?)
        """,
        (f"-{hours} hours",),
    )
    return cur.rowcount


# ---------------------------------------------------------------------------
# Dashboard aggregates (Phase 6)
# ---------------------------------------------------------------------------


def count_by_status(conn: sqlite3.Connection, status: str) -> int:
    return conn.execute(
        "SELECT COUNT(*) FROM tickets WHERE status = ?", (status,)
    ).fetchone()[0]


def count_sla_breached(conn: sqlite3.Connection) -> int:
    return conn.execute(
        "SELECT COUNT(*) FROM tickets WHERE sla_breached = 1"
    ).fetchone()[0]


def count_resolved_since(
    conn: sqlite3.Connection, since_sql_dt: str
) -> int:
    """Count tickets with `resolved_at >= since_sql_dt` (SQLite text)."""
    return conn.execute(
        """
        SELECT COUNT(*) FROM tickets
         WHERE status = 'Resolved'
           AND resolved_at IS NOT NULL
           AND resolved_at >= ?
        """,
        (since_sql_dt,),
    ).fetchone()[0]


def list_unassigned_older_than_minutes(
    conn: sqlite3.Connection, minutes: int
) -> list[sqlite3.Row]:
    """Open or In Progress tickets that have been unassigned for > N min."""
    return list(
        conn.execute(
            """
            SELECT * FROM tickets
             WHERE assigned_to IS NULL
               AND status IN ('Open', 'In Progress')
               AND created_at < datetime('now', ?)
             ORDER BY created_at ASC
            """,
            (f"-{minutes} minutes",),
        )
    )


def breach_breakdown_by_category(
    conn: sqlite3.Connection,
) -> dict[str, int]:
    rows = conn.execute(
        """
        SELECT category, COUNT(*) AS n
          FROM tickets
         WHERE sla_breached = 1
         GROUP BY category
        """
    ).fetchall()
    return {r["category"]: r["n"] for r in rows}


def breach_breakdown_by_priority(
    conn: sqlite3.Connection,
) -> dict[str, int]:
    rows = conn.execute(
        """
        SELECT priority, COUNT(*) AS n
          FROM tickets
         WHERE sla_breached = 1
         GROUP BY priority
        """
    ).fetchall()
    return {r["priority"]: r["n"] for r in rows}


# ---------------------------------------------------------------------------
# Weekly-report aggregates (Phase 6)
# ---------------------------------------------------------------------------


def count_created_between(
    conn: sqlite3.Connection, start_sql_dt: str, end_sql_dt: str
) -> int:
    return conn.execute(
        "SELECT COUNT(*) FROM tickets WHERE created_at >= ? AND created_at < ?",
        (start_sql_dt, end_sql_dt),
    ).fetchone()[0]


def count_resolved_between(
    conn: sqlite3.Connection, start_sql_dt: str, end_sql_dt: str
) -> int:
    return conn.execute(
        """
        SELECT COUNT(*) FROM tickets
         WHERE resolved_at IS NOT NULL
           AND resolved_at >= ?
           AND resolved_at < ?
        """,
        (start_sql_dt, end_sql_dt),
    ).fetchone()[0]


def avg_resolution_minutes_between(
    conn: sqlite3.Connection, start_sql_dt: str, end_sql_dt: str
) -> float | None:
    """Average (resolved_at - created_at) in minutes for tickets resolved
    in the window. Returns None if no tickets matched."""
    row = conn.execute(
        """
        SELECT AVG((julianday(resolved_at) - julianday(created_at)) * 24 * 60)
                 AS avg_minutes
          FROM tickets
         WHERE resolved_at IS NOT NULL
           AND resolved_at >= ?
           AND resolved_at < ?
        """,
        (start_sql_dt, end_sql_dt),
    ).fetchone()
    return row[0] if row and row[0] is not None else None


def breach_breakdown_by_category_created_between(
    conn: sqlite3.Connection, start_sql_dt: str, end_sql_dt: str
) -> dict[str, int]:
    rows = conn.execute(
        """
        SELECT category, COUNT(*) AS n
          FROM tickets
         WHERE sla_breached = 1
           AND created_at >= ?
           AND created_at < ?
         GROUP BY category
        """,
        (start_sql_dt, end_sql_dt),
    ).fetchall()
    return {r["category"]: r["n"] for r in rows}
