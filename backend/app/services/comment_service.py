"""Comment lifecycle service (FR-08, BR-TC-11).

Employees can comment on their own ticket while it's Open. Anyone with
view access on the parent ticket may list the comments.
"""

import sqlite3

from app.deps import UserContext
from app.exceptions import ForbiddenError, NotFoundError
from app.repositories import comment_repo, user_repo
from app.schemas import CommentOut, TicketAuthor
from app.services._access import ensure_view_access, load_ticket_or_404
from app.services._format import format_comment_id, format_ticket_no, to_iso


def add_comment(
    conn: sqlite3.Connection,
    current_user: UserContext,
    ticket_no: str,
    text: str,
) -> CommentOut:
    """Append a comment on behalf of the ticket's original employee."""
    row = load_ticket_or_404(conn, ticket_no)

    # Only the original creator can add comments — don't leak existence to others.
    if current_user.role != "Employee" or row["raised_by"] != current_user.employee_id:
        raise NotFoundError("Ticket not found")
    if row["status"] != "Open":
        raise ForbiddenError(
            "Comments can only be added to tickets with status Open"
        )

    with conn:
        comment_row = comment_repo.insert(
            conn,
            ticket_id=row["id"],
            author_id=current_user.employee_id,
            body=text.strip(),
        )

    return _row_to_comment(
        conn, comment_row, ticket_no=format_ticket_no(row["id"])
    )


def list_comments(
    conn: sqlite3.Connection,
    current_user: UserContext,
    ticket_no: str,
) -> list[CommentOut]:
    """List comments on a ticket — for owner / assigned agent / admin."""
    row = load_ticket_or_404(conn, ticket_no)
    ensure_view_access(current_user, row)
    return [
        _row_to_comment(conn, c)
        for c in comment_repo.list_by_ticket(conn, row["id"])
    ]


def _row_to_comment(
    conn: sqlite3.Connection,
    row: sqlite3.Row,
    *,
    ticket_no: str | None = None,
) -> CommentOut:
    author = user_repo.find_by_employee_id(conn, row["author_id"])
    return CommentOut(
        commentId=format_comment_id(row["id"]),
        text=row["body"],
        author=TicketAuthor(
            employeeId=row["author_id"],
            name=author["name"] if author else row["author_id"],
        ),
        createdAt=to_iso(row["created_at"]),
        ticketNumber=ticket_no,
    )
