"""Shared access-control helpers for ticket-scoped services.

Two services (ticket_service and comment_service) need identical ticket
lookup + view-permission logic. Putting it here avoids drift and keeps
each call-site to one obvious line.
"""

import sqlite3

from app.deps import UserContext
from app.exceptions import NotFoundError
from app.repositories import ticket_repo
from app.services._format import parse_ticket_no


def load_ticket_or_404(
    conn: sqlite3.Connection, ticket_no: str
) -> sqlite3.Row:
    """Look up a ticket by its TKT-XXXX number, or raise 404."""
    ticket_id = parse_ticket_no(ticket_no)
    if ticket_id is None:
        raise NotFoundError(f"Ticket {ticket_no} not found")
    row = ticket_repo.find_by_id(conn, ticket_id)
    if not row:
        raise NotFoundError(f"Ticket {ticket_no} not found")
    return row


def ensure_view_access(user: UserContext, row: sqlite3.Row) -> None:
    """Allow the caller to read this ticket, or raise 404.

    Per docs/ARCHITECTURE.md §6.2:
        Employee  -> own tickets only
        IT Agent  -> assigned to self OR unassigned (the queue + pool)
        IT Admin  -> any ticket

    We raise NotFoundError (not Forbidden) when access is denied so the
    API doesn't reveal whether the ticket exists.
    """
    if user.role == "IT Admin":
        return
    if user.role == "Employee" and row["raised_by"] == user.employee_id:
        return
    if user.role == "IT Agent" and (
        row["assigned_to"] == user.employee_id or row["assigned_to"] is None
    ):
        return
    raise NotFoundError("Ticket not found")
