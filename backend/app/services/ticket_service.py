"""Ticket lifecycle service (BR-TC-*, BR-TR-*, FR-04..FR-08, FR-13..FR-17).

Owns every rule documented in docs/ARCHITECTURE.md §6 that applies to the
ticket lifecycle from creation through resolution / reopen / deletion.
Phase 5 will plug assignment + SLA logic into this same module set.
"""

import sqlite3
from datetime import datetime, timedelta, timezone
from math import ceil

from app import config
from app.deps import UserContext
from app.exceptions import (
    BusinessRuleViolationError,
    ForbiddenError,
    NotFoundError,
)
from app.repositories import audit_repo, comment_repo, ticket_repo, user_repo
from app.schemas import (
    ApiListResponse,
    AuditTrailItem,
    CommentOut,
    StatusChangeOut,
    StatusHistoryItem,
    TicketAuthor,
    TicketCreate,
    TicketCreatedOut,
    TicketDetail,
    TicketIdOut,
    TicketListItem,
)
from app.services import audit_service
from app.services._access import ensure_view_access, load_ticket_or_404
from app.services._format import (
    format_comment_id,
    format_ticket_no,
    parse_sql_datetime,
    to_iso,
)
from app.services.sla_service import is_breached

# Open is the initial state; Closed is set by the SLA scheduler. Only the
# two transitions below are reachable through the manual status endpoint.
_NEXT_STATUS: dict[str, str] = {
    "Open": "In Progress",
    "In Progress": "Resolved",
}


# ===========================================================================
# Create  (FR-04, FR-05, FR-06, BR-TC-*)
# ===========================================================================


def create_ticket(
    conn: sqlite3.Connection,
    current_user: UserContext,
    payload: TicketCreate,
) -> TicketCreatedOut:
    """Insert a new ticket in Open status with an SLA target derived from
    its priority. Writes the matching CREATE audit entry atomically.

    Sequential TKT-XXXX numbering comes from SQLite's INTEGER AUTOINCREMENT
    (NFR-05); the string is formatted in `_format.format_ticket_no`.
    """
    hours = config.SLA_HOURS_BY_PRIORITY[payload.priority]
    sla_target = (
        datetime.now(timezone.utc) + timedelta(hours=hours)
    ).strftime("%Y-%m-%d %H:%M:%S")

    with conn:
        ticket_id = ticket_repo.insert(
            conn,
            raised_by=current_user.employee_id,
            title=payload.title,
            description=payload.description,
            category=payload.category,
            priority=payload.priority,
            notes=payload.notes,
            sla_target_iso=sla_target,
        )
        audit_service.log_create(
            conn, ticket_id=ticket_id, actor_id=current_user.employee_id
        )

    row = ticket_repo.find_by_id(conn, ticket_id)
    assert row is not None  # we just inserted it
    return _row_to_created(row)


# ===========================================================================
# List  (FR-07, BR-RD-01..03, role-scoped)
# ===========================================================================


def list_tickets(
    conn: sqlite3.Connection,
    current_user: UserContext,
    *,
    status: str | None,
    category: str | None,
    priority: str | None,
    sla_breach: bool | None,
    unassigned: bool | None,
    page: int,
    limit: int,
) -> ApiListResponse[TicketListItem]:
    """Role-scoped, filtered, paginated ticket list.

    Employee -> only own tickets.
    IT Agent -> own assigned + the unassigned pool.
    IT Admin -> every ticket.
    """
    scope: dict = {}
    if current_user.role == "Employee":
        scope["raised_by"] = current_user.employee_id
    elif current_user.role == "IT Agent":
        scope["assigned_to"] = current_user.employee_id
        scope["include_unassigned_pool"] = True

    common = {
        **scope,
        "status": status,
        "category": category,
        "priority": priority,
        "sla_breach": sla_breach,
        "unassigned_only": unassigned,
    }

    rows = ticket_repo.list_with_filters(
        conn, **common, limit=limit, offset=(page - 1) * limit
    )
    total = ticket_repo.count_with_filters(conn, **common)

    items = [_row_to_list_item(r) for r in rows]
    total_pages = max(1, ceil(total / limit)) if total else 1
    return ApiListResponse(
        data=items,
        count=total,
        page=page,
        totalPages=total_pages,
        message="Tickets retrieved",
    )


# ===========================================================================
# Get one (full detail with history + comments)
# ===========================================================================


def get_ticket(
    conn: sqlite3.Connection,
    current_user: UserContext,
    ticket_no: str,
) -> TicketDetail:
    """Read a ticket. Access enforced by `_access.ensure_view_access`."""
    row = load_ticket_or_404(conn, ticket_no)
    ensure_view_access(current_user, row)

    creator = user_repo.find_by_employee_id(conn, row["raised_by"])
    created_by = TicketAuthor(
        employeeId=row["raised_by"],
        name=creator["name"] if creator else row["raised_by"],
    )

    history_rows = audit_repo.list_status_changes_by_ticket(conn, row["id"])
    history = [_row_to_history_item(r) for r in history_rows]

    comment_rows = comment_repo.list_by_ticket(conn, row["id"])
    comments = [_row_to_comment(conn, c) for c in comment_rows]

    return TicketDetail(
        ticketNumber=format_ticket_no(row["id"]),
        title=row["title"],
        description=row["description"],
        category=row["category"],
        priority=row["priority"],
        status=row["status"],
        notes=row["notes"],
        createdBy=created_by,
        assignedTo=row["assigned_to"],
        resolutionNote=row["resolution_note"],
        resolvedAt=to_iso(row["resolved_at"]),
        slaBreach=is_breached(row),
        slaTarget=to_iso(row["sla_target"]),
        createdAt=to_iso(row["created_at"]),
        updatedAt=to_iso(row["updated_at"]),
        statusHistory=history,
        comments=comments,
    )


# ===========================================================================
# Change status  (FR-13, FR-14, BR-TR-01..03)
# ===========================================================================


def change_status(
    conn: sqlite3.Connection,
    current_user: UserContext,
    ticket_no: str,
    new_status: str,
    resolution_note: str | None,
) -> StatusChangeOut:
    """Advance a ticket along Open -> In Progress -> Resolved.

    Only the agent currently assigned to the ticket may trigger this.
    A resolution note is mandatory when targeting Resolved.
    """
    # Defence in depth — the route also enforces require_role("IT Agent").
    if current_user.role != "IT Agent":
        raise ForbiddenError("Only IT Agents can update ticket status")

    row = load_ticket_or_404(conn, ticket_no)
    if row["assigned_to"] != current_user.employee_id:
        raise ForbiddenError("You are not the assigned agent for this ticket")

    expected = _NEXT_STATUS.get(row["status"])
    if expected is None or expected != new_status:
        raise BusinessRuleViolationError(
            f"Cannot transition from {row['status']} to {new_status}. "
            "Must follow Open → In Progress → Resolved."
        )

    if new_status == "Resolved" and not (resolution_note and resolution_note.strip()):
        raise BusinessRuleViolationError(
            "Resolution note is required when marking a ticket Resolved"
        )

    with conn:
        if new_status == "In Progress":
            ticket_repo.transition_to_in_progress(conn, row["id"])
        else:  # Resolved
            ticket_repo.transition_to_resolved(
                conn, row["id"], resolution_note.strip()  # type: ignore[union-attr]
            )
        audit_service.log_status_change(
            conn,
            ticket_id=row["id"],
            actor_id=current_user.employee_id,
            from_status=row["status"],
            to_status=new_status,
        )

    updated = ticket_repo.find_by_id(conn, row["id"])
    assert updated is not None
    return StatusChangeOut(
        ticketNumber=format_ticket_no(updated["id"]),
        status=updated["status"],
        resolutionNote=updated["resolution_note"],
        resolvedAt=to_iso(updated["resolved_at"]),
    )


# ===========================================================================
# Reopen  (FR-16, BR-TR-04, BR-TR-05)
# ===========================================================================


def reopen_ticket(
    conn: sqlite3.Connection,
    current_user: UserContext,
    ticket_no: str,
    reason: str,
) -> TicketIdOut:
    """Move a Resolved ticket back to Open within the 24-hour window."""
    row = load_ticket_or_404(conn, ticket_no)

    if row["raised_by"] != current_user.employee_id:
        # Don't reveal whether the ticket exists to other employees.
        raise NotFoundError("Ticket not found")
    if row["status"] != "Resolved":
        raise BusinessRuleViolationError(
            "Only Resolved tickets can be reopened"
        )

    resolved_at = parse_sql_datetime(row["resolved_at"])
    if resolved_at is None:
        # Shouldn't happen — status=Resolved implies resolved_at is set.
        raise BusinessRuleViolationError("Ticket has no resolution timestamp")

    deadline = resolved_at + timedelta(hours=config.REOPEN_WINDOW_HOURS)
    if datetime.now(timezone.utc) > deadline:
        raise BusinessRuleViolationError(
            "Reopen window has expired. Ticket was resolved more than "
            "24 hours ago."
        )

    with conn:
        ticket_repo.transition_to_reopened(conn, row["id"])
        audit_service.log_reopen(
            conn,
            ticket_id=row["id"],
            actor_id=current_user.employee_id,
            reason=reason.strip(),
        )

    return TicketIdOut(ticketNumber=format_ticket_no(row["id"]))


# ===========================================================================
# Delete  (FR-17, BR-TR-09, GAP-03)
# ===========================================================================


def delete_ticket(
    conn: sqlite3.Connection,
    current_user: UserContext,
    ticket_no: str,
) -> TicketIdOut:
    """Permanently remove a ticket.

    IT Admin    -> any ticket, any status.
    Employee    -> own tickets, Open or Closed only.
    IT Agent    -> forbidden (403).
    """
    if current_user.role == "IT Agent":
        raise ForbiddenError("IT Agents cannot delete tickets")

    row = load_ticket_or_404(conn, ticket_no)

    if current_user.role == "Employee":
        if row["raised_by"] != current_user.employee_id:
            raise NotFoundError("Ticket not found")
        if row["status"] not in ("Open", "Closed"):
            raise BusinessRuleViolationError(
                f"Employees may only delete Open or Closed tickets "
                f"(current status: {row['status']})"
            )

    ticket_no_str = format_ticket_no(row["id"])
    with conn:
        # Audit BEFORE the delete — the ON DELETE SET NULL on the FK will
        # auto-null the ticket_id reference once the row is gone, but the
        # ticket_no preserved in `from_value` keeps the entry meaningful.
        audit_service.log_delete(
            conn,
            ticket_id=row["id"],
            actor_id=current_user.employee_id,
            ticket_no=ticket_no_str,
        )
        ticket_repo.delete(conn, row["id"])

    return TicketIdOut(ticketNumber=ticket_no_str)


# ===========================================================================
# Row -> Pydantic mappers
# ===========================================================================


def _row_to_created(row: sqlite3.Row) -> TicketCreatedOut:
    return TicketCreatedOut(
        ticketNumber=format_ticket_no(row["id"]),
        title=row["title"],
        description=row["description"],
        category=row["category"],
        priority=row["priority"],
        status=row["status"],
        notes=row["notes"],
        createdBy=row["raised_by"],
        assignedTo=row["assigned_to"],
        slaTarget=to_iso(row["sla_target"]),
        slaBreach=bool(row["sla_breached"]),
        createdAt=to_iso(row["created_at"]),
        updatedAt=to_iso(row["updated_at"]),
    )


def _row_to_list_item(row: sqlite3.Row) -> TicketListItem:
    return TicketListItem(
        ticketNumber=format_ticket_no(row["id"]),
        title=row["title"],
        category=row["category"],
        priority=row["priority"],
        status=row["status"],
        createdBy=row["raised_by"],
        assignedTo=row["assigned_to"],
        slaBreach=is_breached(row),
        createdAt=to_iso(row["created_at"]),
    )


def _row_to_history_item(row: sqlite3.Row) -> StatusHistoryItem:
    return StatusHistoryItem(
        fromStatus=row["from_value"],
        toStatus=row["to_value"] or "Open",
        changedBy=row["actor_id"],
        changedAt=to_iso(row["created_at"]),
    )


def _row_to_comment(
    conn: sqlite3.Connection, row: sqlite3.Row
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
    )


# ===========================================================================
# Full audit trail (Admin-only view)
# ===========================================================================


def get_audit_trail(
    conn: sqlite3.Connection,
    current_user: UserContext,
    ticket_no: str,
) -> list[AuditTrailItem]:
    """Every audit_log entry for a ticket — assignments, status changes,
    reopens, deletes. Used by the admin ticket detail view.

    Role gating happens at the route layer (Admin only).
    """
    row = load_ticket_or_404(conn, ticket_no)
    entries = audit_repo.list_by_ticket(conn, row["id"])
    return [_row_to_audit_item(conn, e) for e in entries]


def _row_to_audit_item(
    conn: sqlite3.Connection, row: sqlite3.Row
) -> AuditTrailItem:
    actor = user_repo.find_by_employee_id(conn, row["actor_id"])
    return AuditTrailItem(
        action=row["action"],
        fromValue=row["from_value"],
        toValue=row["to_value"],
        actor=TicketAuthor(
            employeeId=row["actor_id"],
            name=actor["name"] if actor else row["actor_id"],
        ),
        reason=row["reason"],
        at=to_iso(row["created_at"]),
    )
