"""Pydantic request and response models.

Field names match the JSON contract in docs/API_SPECIFICATION.md exactly
(camelCase). Services are responsible for translating between snake_case
SQLite rows and these camelCase models — keeps the API contract directly
readable next to the spec and avoids alias-generator magic.
"""

from typing import Generic, Literal, TypeVar

from pydantic import BaseModel, ConfigDict, EmailStr, Field

# ---------------------------------------------------------------------------
# Enums (mirrored from docs/API_SPECIFICATION.md §6 and BRD.txt)
# ---------------------------------------------------------------------------

Role = Literal["Employee", "IT Agent", "IT Admin"]
Category = Literal["Hardware", "Software", "Network", "Access"]
Priority = Literal["P1", "P2", "P3"]
TicketStatus = Literal["Open", "In Progress", "Resolved", "Closed"]
# Only these are valid as the *target* of a manual status update by an agent;
# Open is the initial state, Closed is set by the SLA scheduler.
NextManualStatus = Literal["In Progress", "Resolved"]


# ---------------------------------------------------------------------------
# Common response envelope (docs/API_SPECIFICATION.md §3, §4)
# ---------------------------------------------------------------------------

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    """Standard success envelope: { success, data, message }."""

    success: bool = True
    data: T | None = None
    message: str | None = None


class ApiListResponse(BaseModel, Generic[T]):
    """List envelope with pagination metadata."""

    success: bool = True
    data: list[T] = Field(default_factory=list)
    count: int = 0
    page: int = 1
    totalPages: int = 1
    message: str | None = None


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: list[dict[str, str]] | None = None


class ErrorResponse(BaseModel):
    success: bool = False
    error: ErrorDetail


# ===========================================================================
# 5.1 Auth
# ===========================================================================


class RegisterRequest(BaseModel):
    employeeId: str = Field(..., min_length=1, max_length=20)
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    mobile: str = Field(..., min_length=7, max_length=20)
    role: Role


class LoginRequest(BaseModel):
    email: EmailStr


class VerifyOtpRequest(BaseModel):
    email: EmailStr
    otp: str = Field(..., pattern=r"^\d{4}$")


# ===========================================================================
# 5.2 Users
# ===========================================================================


class UserPublic(BaseModel):
    """Lite user shape returned by register and verify-otp (no mobile)."""

    employeeId: str
    name: str
    email: EmailStr
    role: Role


class UserMe(BaseModel):
    """Full profile returned by GET /users/me."""

    employeeId: str
    name: str
    email: EmailStr
    mobile: str
    role: Role


class UserUpdate(BaseModel):
    """PATCH /users/me — all fields optional, but at least one required.

    The 'at least one' rule is enforced in the service layer rather than
    here so we can return a clean 400 with a documented error code.
    """

    name: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = None
    mobile: str | None = Field(default=None, min_length=7, max_length=20)


class VerifyOtpResponse(BaseModel):
    token: str
    user: UserPublic


class OtpRequestedResponse(BaseModel):
    """Body returned by POST /auth/login (request OTP)."""

    message: str


class AgentSummary(BaseModel):
    """Lite shape for assign/reassign dropdowns: just id + display name."""

    employeeId: str
    name: str


# ===========================================================================
# 5.3 Tickets
# ===========================================================================


class TicketCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=1, max_length=2000)
    category: Category
    priority: Priority
    notes: str | None = Field(default=None, max_length=500)


class TicketListItem(BaseModel):
    """Row in the GET /tickets list response."""

    ticketNumber: str
    title: str
    category: Category
    priority: Priority
    status: TicketStatus
    createdBy: str
    assignedTo: str | None = None
    slaBreach: bool
    createdAt: str  # ISO 8601


class TicketCreatedOut(BaseModel):
    """Response payload from POST /tickets — flat, includes SLA target."""

    ticketNumber: str
    title: str
    description: str
    category: Category
    priority: Priority
    status: TicketStatus
    notes: str | None = None
    createdBy: str
    assignedTo: str | None = None
    slaTarget: str
    slaBreach: bool
    createdAt: str
    updatedAt: str


class TicketAuthor(BaseModel):
    employeeId: str
    name: str


class StatusHistoryItem(BaseModel):
    fromStatus: str | None = None
    toStatus: str
    changedBy: str
    changedAt: str


class AuditTrailItem(BaseModel):
    """Full audit-log row, used by admin ticket detail.

    `action` matches the CHECK constraint on `audit_log.action`.
    Includes ASSIGN / REASSIGN entries that `StatusHistoryItem` omits.
    """

    action: Literal[
        "CREATE", "ASSIGN", "REASSIGN", "STATUS_CHANGE", "REOPEN", "DELETE"
    ]
    fromValue: str | None = None
    toValue: str | None = None
    actor: "TicketAuthor"
    reason: str | None = None
    at: str


class CommentOut(BaseModel):
    """Comment shape used inside ticket detail and comment endpoints."""

    commentId: str
    text: str
    author: TicketAuthor
    createdAt: str
    # Included in standalone comment responses, omitted inside ticket detail.
    ticketNumber: str | None = None


class TicketDetail(BaseModel):
    """Full payload for GET /tickets/:ticketNumber."""

    ticketNumber: str
    title: str
    description: str
    category: Category
    priority: Priority
    status: TicketStatus
    notes: str | None = None
    createdBy: TicketAuthor
    assignedTo: str | None = None
    resolutionNote: str | None = None
    resolvedAt: str | None = None
    slaBreach: bool
    slaTarget: str
    createdAt: str
    updatedAt: str
    statusHistory: list[StatusHistoryItem] = Field(default_factory=list)
    comments: list[CommentOut] = Field(default_factory=list)


class AssignRequest(BaseModel):
    """PATCH /tickets/:id/assign — assignTo omitted for agent self-assign."""

    assignTo: str | None = Field(default=None, min_length=1, max_length=20)


class ReassignRequest(BaseModel):
    assignTo: str = Field(..., min_length=1, max_length=20)
    comment: str = Field(..., min_length=1, max_length=500)


class StatusUpdateRequest(BaseModel):
    status: NextManualStatus
    resolutionNote: str | None = Field(
        default=None, min_length=1, max_length=2000
    )


class ReopenRequest(BaseModel):
    reason: str = Field(..., min_length=1, max_length=500)


# Small action-response shapes (the lighter payloads in some 200/201 OKs)


class TicketIdOut(BaseModel):
    ticketNumber: str


class AssignmentOut(BaseModel):
    ticketNumber: str
    assignedTo: str | None
    status: TicketStatus | None = None


class StatusChangeOut(BaseModel):
    ticketNumber: str
    status: TicketStatus
    resolutionNote: str | None = None
    resolvedAt: str | None = None


# ===========================================================================
# 5.4 Comments
# ===========================================================================


class CommentCreate(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000)


# ===========================================================================
# 5.5 Dashboard
# ===========================================================================


class UnassignedTicketSummary(BaseModel):
    ticketNumber: str
    title: str
    priority: Priority
    minutesUnassigned: int
    createdAt: str


class AdminDashboard(BaseModel):
    openCount: int
    inProgressCount: int
    resolvedTodayCount: int
    slaBreachedCount: int
    unassignedOver30Min: list[UnassignedTicketSummary] = Field(
        default_factory=list
    )
    slaBreachByCategory: dict[str, int] = Field(default_factory=dict)
    slaBreachByPriority: dict[str, int] = Field(default_factory=dict)


class WeeklyReport(BaseModel):
    weekStart: str  # ISO date (YYYY-MM-DD)
    weekEnd: str
    totalTicketsCreated: int
    totalTicketsResolved: int
    avgResolutionTimeMinutes: int
    breachCountByCategory: dict[str, int] = Field(default_factory=dict)


class AgentQueueTicket(BaseModel):
    ticketNumber: str
    title: str
    priority: Priority
    createdAt: str


class AgentDashboard(BaseModel):
    open: list[AgentQueueTicket] = Field(default_factory=list)
    inProgress: list[AgentQueueTicket] = Field(default_factory=list)
    resolved: list[AgentQueueTicket] = Field(default_factory=list)


class StageStatus(BaseModel):
    reached: bool
    at: str | None = None


class EmployeeStages(BaseModel):
    open: StageStatus
    inProgress: StageStatus
    resolved: StageStatus
    closed: StageStatus


class EmployeeTrackerItem(BaseModel):
    ticketNumber: str
    title: str
    status: TicketStatus
    priority: Priority
    stages: EmployeeStages
