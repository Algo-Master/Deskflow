"""User table data access — pure SQL, no business logic."""

import sqlite3


def find_by_employee_id(
    conn: sqlite3.Connection, employee_id: str
) -> sqlite3.Row | None:
    return conn.execute(
        "SELECT * FROM users WHERE employee_id = ?", (employee_id,)
    ).fetchone()


def find_by_email(
    conn: sqlite3.Connection, email: str
) -> sqlite3.Row | None:
    return conn.execute(
        "SELECT * FROM users WHERE email = ?", (email,)
    ).fetchone()


def email_in_use_by_other(
    conn: sqlite3.Connection, email: str, employee_id: str
) -> bool:
    """True if `email` belongs to a user other than `employee_id`."""
    row = conn.execute(
        "SELECT 1 FROM users WHERE email = ? AND employee_id != ? LIMIT 1",
        (email, employee_id),
    ).fetchone()
    return row is not None


def insert(
    conn: sqlite3.Connection,
    employee_id: str,
    name: str,
    email: str,
    mobile: str,
    role: str,
) -> sqlite3.Row:
    """Insert a new user. Caller must handle sqlite3.IntegrityError on
    duplicate employee_id or email."""
    conn.execute(
        """
        INSERT INTO users (employee_id, name, email, mobile, role)
        VALUES (?, ?, ?, ?, ?)
        """,
        (employee_id, name, email, mobile, role),
    )
    return find_by_employee_id(conn, employee_id)  # type: ignore[return-value]


def update_profile(
    conn: sqlite3.Connection,
    employee_id: str,
    *,
    name: str | None = None,
    email: str | None = None,
    mobile: str | None = None,
) -> sqlite3.Row | None:
    """Update only the provided fields; None means 'leave unchanged'.

    Returns the updated row, or None if no user matches `employee_id`.
    Caller is responsible for the 'at least one field provided' rule and
    for handling sqlite3.IntegrityError on email collisions.
    """
    cur = conn.execute(
        """
        UPDATE users
           SET name   = COALESCE(?, name),
               email  = COALESCE(?, email),
               mobile = COALESCE(?, mobile)
         WHERE employee_id = ?
        """,
        (name, email, mobile, employee_id),
    )
    if cur.rowcount == 0:
        return None
    return find_by_employee_id(conn, employee_id)


def list_agents(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    """Return all IT Agents, ordered by name — used by the admin assign UI."""
    return list(
        conn.execute(
            "SELECT * FROM users WHERE role = 'IT Agent' ORDER BY name"
        )
    )
