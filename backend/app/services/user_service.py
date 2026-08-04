"""User profile use cases for the authenticated caller.

Owns the rules in BRD §3 FR-03:
  * Any user can read their own profile.
  * Any user can update name / mobile / email only — employeeId and
    role are immutable.
  * Updated email must remain unique system-wide.
"""

import sqlite3

from app.deps import UserContext
from app.exceptions import ConflictError, NotFoundError, ValidationError
from app.repositories import user_repo
from app.schemas import AgentSummary, UserMe, UserUpdate


def get_me(conn: sqlite3.Connection, current_user: UserContext) -> UserMe:
    row = user_repo.find_by_employee_id(conn, current_user.employee_id)
    if not row:
        # JWT is valid but the user was deleted out from under us.
        raise NotFoundError("User not found")
    return _row_to_me(row)


def update_me(
    conn: sqlite3.Connection,
    current_user: UserContext,
    payload: UserUpdate,
) -> UserMe:
    """Patch the caller's profile. Only name / email / mobile honoured.

    At least one of those three must be present and non-null; otherwise
    we return a 400 rather than silently no-op.
    """
    provided = payload.model_dump(exclude_unset=True)
    fields: dict[str, str] = {}
    for key in ("name", "email", "mobile"):
        value = provided.get(key)
        if value is not None:
            fields[key] = value.lower() if key == "email" else value

    if not fields:
        raise ValidationError(
            "At least one of name, email, or mobile must be provided"
        )

    if "email" in fields and user_repo.email_in_use_by_other(
        conn, fields["email"], current_user.employee_id
    ):
        raise ConflictError("This email is already in use")

    try:
        with conn:
            row = user_repo.update_profile(
                conn,
                current_user.employee_id,
                name=fields.get("name"),
                email=fields.get("email"),
                mobile=fields.get("mobile"),
            )
    except sqlite3.IntegrityError as exc:
        # Race: another request claimed the email between our check and ours.
        raise ConflictError("This email is already in use") from exc

    if not row:
        raise NotFoundError("User not found")
    return _row_to_me(row)


def _row_to_me(row: sqlite3.Row) -> UserMe:
    """Translate a snake_case users row into the camelCase API model."""
    return UserMe(
        employeeId=row["employee_id"],
        name=row["name"],
        email=row["email"],
        mobile=row["mobile"],
        role=row["role"],
    )


def list_agents(conn: sqlite3.Connection) -> list[AgentSummary]:
    """Return all IT Agents for assign/reassign UI dropdowns."""
    return [
        AgentSummary(employeeId=r["employee_id"], name=r["name"])
        for r in user_repo.list_agents(conn)
    ]
