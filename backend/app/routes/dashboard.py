"""Dashboard routes (Phase 6).

Endpoints (docs/API_SPECIFICATION.md §5.5):
    GET /api/v1/dashboard/admin                — IT Admin
    GET /api/v1/dashboard/admin/weekly-report  — IT Admin
    GET /api/v1/dashboard/agent                — IT Agent
    GET /api/v1/dashboard/employee             — Employee
"""

import sqlite3
from datetime import date

from fastapi import APIRouter, Depends, Query

from app import config
from app.deps import UserContext, get_current_user, get_db, require_role
from app.schemas import (
    AdminDashboard,
    AgentDashboard,
    ApiListResponse,
    ApiResponse,
    EmployeeTrackerItem,
    WeeklyReport,
)
from app.services import dashboard_service

router = APIRouter(
    prefix=f"{config.API_V1_PREFIX}/dashboard", tags=["dashboard"]
)


@router.get(
    "/admin",
    response_model=ApiResponse[AdminDashboard],
    response_model_exclude_none=True,
    summary="Admin dashboard summary (KPIs + SLA + unassigned alerts)",
)
def admin_dashboard(
    _: None = Depends(require_role("IT Admin")),
    conn: sqlite3.Connection = Depends(get_db),
) -> ApiResponse[AdminDashboard]:
    return ApiResponse(data=dashboard_service.admin_dashboard(conn))


@router.get(
    "/admin/weekly-report",
    response_model=ApiResponse[WeeklyReport],
    response_model_exclude_none=True,
    summary="Admin weekly summary report",
)
def admin_weekly_report(
    week_of: date | None = Query(default=None, alias="weekOf"),
    _: None = Depends(require_role("IT Admin")),
    conn: sqlite3.Connection = Depends(get_db),
) -> ApiResponse[WeeklyReport]:
    return ApiResponse(
        data=dashboard_service.weekly_report(conn, week_of)
    )


@router.get(
    "/agent",
    response_model=ApiResponse[AgentDashboard],
    response_model_exclude_none=True,
    summary="Agent's tickets grouped by status",
)
def agent_dashboard(
    current_user: UserContext = Depends(get_current_user),
    _: None = Depends(require_role("IT Agent")),
    conn: sqlite3.Connection = Depends(get_db),
) -> ApiResponse[AgentDashboard]:
    return ApiResponse(
        data=dashboard_service.agent_dashboard(
            conn, current_user.employee_id
        )
    )


@router.get(
    "/employee",
    response_model=ApiListResponse[EmployeeTrackerItem],
    response_model_exclude_none=True,
    summary="Employee tickets with stage indicators",
)
def employee_tracker(
    current_user: UserContext = Depends(get_current_user),
    _: None = Depends(require_role("Employee")),
    conn: sqlite3.Connection = Depends(get_db),
) -> ApiListResponse[EmployeeTrackerItem]:
    items = dashboard_service.employee_tracker(
        conn, current_user.employee_id
    )
    return ApiListResponse(data=items, count=len(items))
