"""Ticket routes (Phases 4 + 5 — lifecycle and assignment).

Endpoints (docs/API_SPECIFICATION.md §5.3):
    POST   /api/v1/tickets                       — Employee
    GET    /api/v1/tickets                       — any (role-filtered)
    GET    /api/v1/tickets/{ticket_no}           — owner/assignee/admin
    PATCH  /api/v1/tickets/{ticket_no}/assign    — Admin or self-assign Agent
    PATCH  /api/v1/tickets/{ticket_no}/reassign  — currently-assigned Agent
    PATCH  /api/v1/tickets/{ticket_no}/status    — assigned Agent
    POST   /api/v1/tickets/{ticket_no}/reopen    — original Employee, < 24h
    DELETE /api/v1/tickets/{ticket_no}           — Admin (any) / Employee (own)
"""

import sqlite3

from fastapi import APIRouter, Depends, Query
from fastapi import status as http_status

from app import config
from app.deps import UserContext, get_current_user, get_db, require_role
from app.schemas import (
    ApiListResponse,
    ApiResponse,
    AssignRequest,
    AssignmentOut,
    AuditTrailItem,
    Category,
    Priority,
    ReassignRequest,
    ReopenRequest,
    StatusChangeOut,
    StatusUpdateRequest,
    TicketCreate,
    TicketCreatedOut,
    TicketDetail,
    TicketIdOut,
    TicketListItem,
    TicketStatus,
)
from app.services import assignment_service, ticket_service

router = APIRouter(prefix=f"{config.API_V1_PREFIX}/tickets", tags=["tickets"])


@router.post(
    "",
    response_model=ApiResponse[TicketCreatedOut],
    status_code=http_status.HTTP_201_CREATED,
    summary="Create a ticket (Employee only)",
)
def create_ticket(
    payload: TicketCreate,
    current_user: UserContext = Depends(get_current_user),
    _: None = Depends(require_role("Employee")),
    conn: sqlite3.Connection = Depends(get_db),
) -> ApiResponse[TicketCreatedOut]:
    ticket = ticket_service.create_ticket(conn, current_user, payload)
    return ApiResponse(data=ticket, message="Ticket created successfully")


@router.get(
    "",
    response_model=ApiListResponse[TicketListItem],
    summary="List tickets (role-filtered)",
)
def list_tickets(
    current_user: UserContext = Depends(get_current_user),
    conn: sqlite3.Connection = Depends(get_db),
    status_: TicketStatus | None = Query(default=None, alias="status"),
    category: Category | None = Query(default=None),
    priority: Priority | None = Query(default=None),
    sla_breach: bool | None = Query(default=None, alias="slaBreach"),
    unassigned: bool | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
) -> ApiListResponse[TicketListItem]:
    return ticket_service.list_tickets(
        conn,
        current_user,
        status=status_,
        category=category,
        priority=priority,
        sla_breach=sla_breach,
        unassigned=unassigned,
        page=page,
        limit=limit,
    )


@router.get(
    "/{ticket_no}",
    response_model=ApiResponse[TicketDetail],
    response_model_exclude_none=True,
    summary="Get ticket detail (owner / assigned agent / admin)",
)
def get_ticket(
    ticket_no: str,
    current_user: UserContext = Depends(get_current_user),
    conn: sqlite3.Connection = Depends(get_db),
) -> ApiResponse[TicketDetail]:
    detail = ticket_service.get_ticket(conn, current_user, ticket_no)
    return ApiResponse(data=detail)


@router.patch(
    "/{ticket_no}/assign",
    response_model=ApiResponse[AssignmentOut],
    response_model_exclude_none=True,
    summary="Assign a ticket (Admin to any agent; Agent self-assign)",
)
def assign_ticket(
    ticket_no: str,
    payload: AssignRequest,
    current_user: UserContext = Depends(get_current_user),
    conn: sqlite3.Connection = Depends(get_db),
) -> ApiResponse[AssignmentOut]:
    # Two roles are permitted (Admin + Agent); the service decides which
    # branch applies based on current_user.role.
    result = assignment_service.assign(
        conn, current_user, ticket_no, payload.assignTo
    )
    return ApiResponse(
        data=result, message=f"Ticket assigned to {result.assignedTo}"
    )


@router.patch(
    "/{ticket_no}/reassign",
    response_model=ApiResponse[AssignmentOut],
    response_model_exclude_none=True,
    summary="Reassign a ticket to another IT Agent (currently-assigned agent only)",
)
def reassign_ticket(
    ticket_no: str,
    payload: ReassignRequest,
    current_user: UserContext = Depends(get_current_user),
    _: None = Depends(require_role("IT Agent")),
    conn: sqlite3.Connection = Depends(get_db),
) -> ApiResponse[AssignmentOut]:
    result = assignment_service.reassign(
        conn, current_user, ticket_no, payload.assignTo, payload.comment
    )
    return ApiResponse(
        data=result, message=f"Ticket reassigned to {result.assignedTo}"
    )


@router.patch(
    "/{ticket_no}/status",
    response_model=ApiResponse[StatusChangeOut],
    summary="Update ticket status (assigned IT Agent only)",
)
def update_status(
    ticket_no: str,
    payload: StatusUpdateRequest,
    current_user: UserContext = Depends(get_current_user),
    _: None = Depends(require_role("IT Agent")),
    conn: sqlite3.Connection = Depends(get_db),
) -> ApiResponse[StatusChangeOut]:
    result = ticket_service.change_status(
        conn,
        current_user,
        ticket_no,
        payload.status,
        payload.resolutionNote,
    )
    return ApiResponse(
        data=result, message=f"Ticket status updated to {result.status}"
    )


@router.post(
    "/{ticket_no}/reopen",
    response_model=ApiResponse[TicketIdOut],
    summary="Reopen a Resolved ticket (Employee creator, within 24h)",
)
def reopen(
    ticket_no: str,
    payload: ReopenRequest,
    current_user: UserContext = Depends(get_current_user),
    _: None = Depends(require_role("Employee")),
    conn: sqlite3.Connection = Depends(get_db),
) -> ApiResponse[TicketIdOut]:
    result = ticket_service.reopen_ticket(
        conn, current_user, ticket_no, payload.reason
    )
    return ApiResponse(data=result, message="Ticket reopened")


@router.delete(
    "/{ticket_no}",
    response_model=ApiResponse[TicketIdOut],
    summary="Delete a ticket (Admin any; Employee own Open/Closed; Agent forbidden)",
)
def delete_ticket(
    ticket_no: str,
    current_user: UserContext = Depends(get_current_user),
    conn: sqlite3.Connection = Depends(get_db),
) -> ApiResponse[TicketIdOut]:
    # Two roles are allowed (Admin + Employee); the service raises 403 for
    # Agents. require_role can't express OR, so we let the service decide.
    result = ticket_service.delete_ticket(conn, current_user, ticket_no)
    return ApiResponse(data=result, message="Ticket deleted permanently")


@router.get(
    "/{ticket_no}/audit-trail",
    response_model=ApiListResponse[AuditTrailItem],
    response_model_exclude_none=True,
    summary="Full audit-log trail for a ticket (Admin only)",
)
def get_audit_trail(
    ticket_no: str,
    current_user: UserContext = Depends(get_current_user),
    _: None = Depends(require_role("IT Admin")),
    conn: sqlite3.Connection = Depends(get_db),
) -> ApiListResponse[AuditTrailItem]:
    items = ticket_service.get_audit_trail(conn, current_user, ticket_no)
    return ApiListResponse(data=items, count=len(items))
