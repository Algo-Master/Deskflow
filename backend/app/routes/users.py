"""User routes (Phase 3) — authenticated.

Endpoints (docs/API_SPECIFICATION.md §5.2 plus a small Phase-7 addition):
    GET   /api/v1/users/me      — any role
    PATCH /api/v1/users/me      — any role (name/email/mobile only)
    GET   /api/v1/users/agents  — admin/agent (assign-dropdown helper)
"""

import sqlite3

from fastapi import APIRouter, Depends

from app import config
from app.deps import UserContext, get_current_user, get_db, require_role
from app.schemas import AgentSummary, ApiListResponse, ApiResponse, UserMe, UserUpdate
from app.services import user_service

router = APIRouter(prefix=f"{config.API_V1_PREFIX}/users", tags=["users"])


@router.get(
    "/me",
    response_model=ApiResponse[UserMe],
    response_model_exclude_none=True,
    summary="Get the authenticated user's profile",
)
def get_me(
    current_user: UserContext = Depends(get_current_user),
    conn: sqlite3.Connection = Depends(get_db),
) -> ApiResponse[UserMe]:
    profile = user_service.get_me(conn, current_user)
    return ApiResponse(data=profile)


@router.patch(
    "/me",
    response_model=ApiResponse[UserMe],
    summary="Update the authenticated user's profile",
)
def update_me(
    payload: UserUpdate,
    current_user: UserContext = Depends(get_current_user),
    conn: sqlite3.Connection = Depends(get_db),
) -> ApiResponse[UserMe]:
    profile = user_service.update_me(conn, current_user, payload)
    return ApiResponse(data=profile, message="Profile updated successfully")


@router.get(
    "/agents",
    response_model=ApiListResponse[AgentSummary],
    summary="List all IT Agents (admin assign + agent reassign dropdowns)",
)
def list_agents(
    _: None = Depends(require_role("IT Admin", "IT Agent")),
    conn: sqlite3.Connection = Depends(get_db),
) -> ApiListResponse[AgentSummary]:
    agents = user_service.list_agents(conn)
    return ApiListResponse(data=agents, count=len(agents))
