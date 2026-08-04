"""Small formatting helpers shared across the services package.

Kept in one tiny module so every service uses the same `TKT-XXXX`
formatting and ISO-datetime rules — and so the API contract details
don't leak into business logic.
"""

from datetime import datetime, timezone


def format_ticket_no(ticket_id: int) -> str:
    """Render a numeric ticket id as the user-facing TKT-XXXX string."""
    return f"TKT-{ticket_id:04d}"


def parse_ticket_no(ticket_no: str) -> int | None:
    """Parse a TKT-XXXX string back into its numeric id.

    Returns None for malformed input (used by services to raise 404).
    """
    if not ticket_no.startswith("TKT-"):
        return None
    try:
        return int(ticket_no[4:])
    except ValueError:
        return None


def format_comment_id(comment_id: int) -> str:
    return f"cmt-{comment_id:04d}"


def to_iso(sql_datetime: str | None) -> str | None:
    """Convert SQLite's 'YYYY-MM-DD HH:MM:SS' (naive UTC) into the ISO
    8601 form the API spec uses ('YYYY-MM-DDTHH:MM:SSZ').

    Returns None when given None — handy for nullable datetime columns.
    """
    if not sql_datetime:
        return None
    return sql_datetime.replace(" ", "T") + "Z"


def now_sql() -> str:
    """Current UTC time formatted to match SQLite's `datetime('now')`."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def parse_sql_datetime(s: str | None) -> datetime | None:
    """Parse a SQLite-stored 'YYYY-MM-DD HH:MM:SS' as a tz-aware UTC datetime."""
    if not s:
        return None
    return datetime.strptime(s, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
