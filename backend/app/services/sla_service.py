"""SLA service (BR-SLA-*, FR-18..FR-21, BR-TR-07).

Two responsibilities:
  * `is_breached(row)` — pure check used by ticket-fetch paths so the
    API always shows up-to-the-second breach state, not just whatever
    the last scheduler tick wrote.
  * `run_scan(conn)` — batch update used by the scheduler (and by the
    dev-mode `POST /dev/run-sla-scan` endpoint).
"""

import sqlite3
from datetime import datetime, timezone

from app import config
from app.repositories import ticket_repo
from app.services._format import parse_sql_datetime


def is_breached(row: sqlite3.Row) -> bool:
    """Has this ticket missed its SLA target?

    Permanent once true (BR-SLA): a Resolved/Closed ticket that was
    flagged before resolution stays flagged. A ticket that resolved on
    time stays clean.
    """
    if row["sla_breached"]:
        return True
    if row["status"] in ("Resolved", "Closed"):
        return False
    target = parse_sql_datetime(row["sla_target"])
    if target is None:
        return False
    return datetime.now(timezone.utc) > target


def run_scan(conn: sqlite3.Connection) -> dict[str, int]:
    """Mark fresh SLA breaches and auto-close stale Resolved tickets.

    Returns counts of rows touched, for logging / the dev endpoint
    response. Both updates run in a single transaction.
    """
    with conn:
        breached = ticket_repo.mark_overdue_as_breached(conn)
        closed = ticket_repo.auto_close_resolved_older_than(
            conn, hours=config.AUTO_CLOSE_AFTER_RESOLVED_HOURS
        )
    return {"breachedFlagged": breached, "ticketsAutoClosed": closed}
