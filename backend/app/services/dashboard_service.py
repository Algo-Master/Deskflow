"""Dashboard aggregates (FR-22..FR-25).

Four read-only views:
  * admin_dashboard      — KPI cards + unassigned alerts + SLA breakdowns
  * weekly_report        — totals + avg resolution + breach by category
  * agent_dashboard      — agent's tickets grouped by status
  * employee_tracker     — employee's tickets with per-stage timestamps
"""

import sqlite3
from datetime import date, datetime, timedelta, timezone

from app import config
from app.repositories import audit_repo, ticket_repo
from app.schemas import (
    AdminDashboard,
    AgentDashboard,
    AgentQueueTicket,
    EmployeeStages,
    EmployeeTrackerItem,
    StageStatus,
    UnassignedTicketSummary,
    WeeklyReport,
)
from app.services._format import (
    format_ticket_no,
    parse_sql_datetime,
    to_iso,
)


# ===========================================================================
# Admin dashboard (FR-22)
# ===========================================================================


def admin_dashboard(conn: sqlite3.Connection) -> AdminDashboard:
    open_count = ticket_repo.count_by_status(conn, "Open")
    in_progress_count = ticket_repo.count_by_status(conn, "In Progress")

    today_start = datetime.now(timezone.utc).strftime("%Y-%m-%d 00:00:00")
    resolved_today_count = ticket_repo.count_resolved_since(conn, today_start)
    sla_breached_count = ticket_repo.count_sla_breached(conn)

    now = datetime.now(timezone.utc)
    unassigned = []
    for row in ticket_repo.list_unassigned_older_than_minutes(
        conn, config.UNASSIGNED_FLAG_MINUTES
    ):
        created = parse_sql_datetime(row["created_at"])
        minutes = (
            int((now - created).total_seconds() / 60) if created else 0
        )
        unassigned.append(
            UnassignedTicketSummary(
                ticketNumber=format_ticket_no(row["id"]),
                title=row["title"],
                priority=row["priority"],
                minutesUnassigned=minutes,
                createdAt=to_iso(row["created_at"]),
            )
        )

    # Initialise with all keys so the dashboard renders zeros, not gaps.
    by_category = {"Hardware": 0, "Software": 0, "Network": 0, "Access": 0}
    by_category.update(ticket_repo.breach_breakdown_by_category(conn))
    by_priority = {"P1": 0, "P2": 0, "P3": 0}
    by_priority.update(ticket_repo.breach_breakdown_by_priority(conn))

    return AdminDashboard(
        openCount=open_count,
        inProgressCount=in_progress_count,
        resolvedTodayCount=resolved_today_count,
        slaBreachedCount=sla_breached_count,
        unassignedOver30Min=unassigned,
        slaBreachByCategory=by_category,
        slaBreachByPriority=by_priority,
    )


# ===========================================================================
# Weekly report (FR-24)
# ===========================================================================


def weekly_report(
    conn: sqlite3.Connection, week_of: date | None = None
) -> WeeklyReport:
    """Aggregate Mon–Sun for the week containing `week_of` (defaults to today)."""
    reference = week_of or date.today()
    monday, sunday = _week_bounds(reference)
    start_sql = f"{monday.isoformat()} 00:00:00"
    end_sql = f"{(sunday + timedelta(days=1)).isoformat()} 00:00:00"

    created_count = ticket_repo.count_created_between(conn, start_sql, end_sql)
    resolved_count = ticket_repo.count_resolved_between(
        conn, start_sql, end_sql
    )
    avg_minutes = ticket_repo.avg_resolution_minutes_between(
        conn, start_sql, end_sql
    )

    by_category = {"Hardware": 0, "Software": 0, "Network": 0, "Access": 0}
    by_category.update(
        ticket_repo.breach_breakdown_by_category_created_between(
            conn, start_sql, end_sql
        )
    )

    return WeeklyReport(
        weekStart=monday.isoformat(),
        weekEnd=sunday.isoformat(),
        totalTicketsCreated=created_count,
        totalTicketsResolved=resolved_count,
        avgResolutionTimeMinutes=int(round(avg_minutes)) if avg_minutes else 0,
        breachCountByCategory=by_category,
    )


# ===========================================================================
# Agent dashboard (FR-23)
# ===========================================================================


def agent_dashboard(
    conn: sqlite3.Connection, agent_id: str
) -> AgentDashboard:
    """An agent's currently-assigned tickets, grouped by status."""

    def _queue(status: str) -> list[AgentQueueTicket]:
        rows = ticket_repo.list_with_filters(
            conn,
            assigned_to=agent_id,
            status=status,
            limit=100,
            offset=0,
        )
        return [
            AgentQueueTicket(
                ticketNumber=format_ticket_no(r["id"]),
                title=r["title"],
                priority=r["priority"],
                createdAt=to_iso(r["created_at"]),
            )
            for r in rows
        ]

    return AgentDashboard(
        open=_queue("Open"),
        inProgress=_queue("In Progress"),
        resolved=_queue("Resolved"),
    )


# ===========================================================================
# Employee tracker (FR-25)
# ===========================================================================


def employee_tracker(
    conn: sqlite3.Connection, employee_id: str
) -> list[EmployeeTrackerItem]:
    rows = ticket_repo.list_with_filters(
        conn, raised_by=employee_id, limit=100, offset=0
    )
    return [
        EmployeeTrackerItem(
            ticketNumber=format_ticket_no(row["id"]),
            title=row["title"],
            status=row["status"],
            priority=row["priority"],
            stages=_build_stages(conn, row),
        )
        for row in rows
    ]


def _build_stages(
    conn: sqlite3.Connection, row: sqlite3.Row
) -> EmployeeStages:
    """When did this ticket hit each lifecycle stage?

    Open       — created_at (always reached)
    InProgress — first STATUS_CHANGE landing on 'In Progress' (audit log)
    Resolved   — resolved_at (NULL until first Resolved)
    Closed     — closed_at (set by the SLA scheduler's auto-close)
    """
    in_progress_audit = audit_repo.find_first_transition_to(
        conn, row["id"], "In Progress"
    )
    in_progress_at = (
        to_iso(in_progress_audit["created_at"]) if in_progress_audit else None
    )
    return EmployeeStages(
        open=StageStatus(reached=True, at=to_iso(row["created_at"])),
        inProgress=StageStatus(
            reached=in_progress_at is not None, at=in_progress_at
        ),
        resolved=StageStatus(
            reached=row["resolved_at"] is not None,
            at=to_iso(row["resolved_at"]),
        ),
        closed=StageStatus(
            reached=row["closed_at"] is not None,
            at=to_iso(row["closed_at"]),
        ),
    )


# ===========================================================================
# Helpers
# ===========================================================================


def _week_bounds(reference: date) -> tuple[date, date]:
    """Return (Monday, Sunday) of the ISO week containing `reference`."""
    monday = reference - timedelta(days=reference.weekday())
    return monday, monday + timedelta(days=6)
