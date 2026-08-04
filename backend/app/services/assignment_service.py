"""Assignment service (FR-09..FR-12, BR-TA-*).

Owns who-can-assign-what rules:
  * IT Admin assigns any ticket to any IT Agent.
  * IT Agent self-assigns an unassigned ticket — atomic to win the race
    against another agent claiming at the same instant.
  * The current assignee reassigns to a different IT Agent with a
    mandatory comment that lands in the audit log.
"""

import sqlite3

from app.deps import UserContext
from app.exceptions import (
    BusinessRuleViolationError,
    ConflictError,
    ForbiddenError,
    ValidationError,
)
from app.repositories import ticket_repo, user_repo
from app.schemas import AssignmentOut
from app.services import audit_service
from app.services._access import load_ticket_or_404
from app.services._format import format_ticket_no


def assign(
    conn: sqlite3.Connection,
    current_user: UserContext,
    ticket_no: str,
    assign_to: str | None,
) -> AssignmentOut:
    """Admin: overwrite assignee. Agent: claim if currently unassigned."""
    row = load_ticket_or_404(conn, ticket_no)

    if current_user.role == "IT Admin":
        if not assign_to:
            raise ValidationError("assignTo is required when assigning as Admin")
        _require_valid_agent(conn, assign_to)
        with conn:
            previous = row["assigned_to"]
            ticket_repo.assign(conn, row["id"], assign_to)
            audit_service.log_assign(
                conn,
                ticket_id=row["id"],
                actor_id=current_user.employee_id,
                agent_id=assign_to,
                previous_agent_id=previous,
            )
        target = assign_to

    elif current_user.role == "IT Agent":
        # Agents may only self-assign. Treat an explicit assignTo set to
        # someone else as a Forbidden, never silently swap targets.
        if assign_to and assign_to != current_user.employee_id:
            raise ForbiddenError("IT Agents can only self-assign")
        target = current_user.employee_id

        with conn:
            claimed = ticket_repo.assign_if_unassigned(conn, row["id"], target)
            if not claimed:
                raise ConflictError(
                    "This ticket has just been assigned to another agent"
                )
            audit_service.log_assign(
                conn,
                ticket_id=row["id"],
                actor_id=current_user.employee_id,
                agent_id=target,
                previous_agent_id=None,
            )

    else:
        raise ForbiddenError("Only IT Admin or IT Agent can assign tickets")

    refreshed = ticket_repo.find_by_id(conn, row["id"])
    assert refreshed is not None
    return AssignmentOut(
        ticketNumber=format_ticket_no(row["id"]),
        assignedTo=target,
        status=refreshed["status"],
    )


def reassign(
    conn: sqlite3.Connection,
    current_user: UserContext,
    ticket_no: str,
    assign_to: str,
    comment: str,
) -> AssignmentOut:
    """Hand a ticket off to another IT Agent with a mandatory comment."""
    row = load_ticket_or_404(conn, ticket_no)

    if current_user.role != "IT Agent":
        raise ForbiddenError("Only IT Agents can reassign tickets")
    if row["assigned_to"] != current_user.employee_id:
        raise ForbiddenError("Only the currently-assigned agent can reassign")
    if assign_to == current_user.employee_id:
        raise BusinessRuleViolationError("Cannot reassign a ticket to yourself")

    _require_valid_agent(conn, assign_to)

    with conn:
        previous = row["assigned_to"]
        ticket_repo.reassign(conn, row["id"], assign_to)
        audit_service.log_reassign(
            conn,
            ticket_id=row["id"],
            actor_id=current_user.employee_id,
            from_agent=previous,
            to_agent=assign_to,
            comment=comment.strip(),
        )

    return AssignmentOut(
        ticketNumber=format_ticket_no(row["id"]),
        assignedTo=assign_to,
    )


def _require_valid_agent(conn: sqlite3.Connection, employee_id: str) -> None:
    """Ensure the target exists and has the IT Agent role."""
    user = user_repo.find_by_employee_id(conn, employee_id)
    if not user or user["role"] != "IT Agent":
        raise ValidationError(
            f"{employee_id} is not a valid IT Agent"
        )
