"""Comment routes (Phase 4).

Endpoints (docs/API_SPECIFICATION.md §5.4):
    POST /api/v1/tickets/{ticket_no}/comments  — Employee (own, Open)
    GET  /api/v1/tickets/{ticket_no}/comments  — owner / assignee / admin

Shares the /api/v1/tickets prefix with tickets.py because every comment
endpoint is nested under a ticket. They live in a separate file to keep
tickets.py focused on the ticket lifecycle.
"""

import sqlite3

from fastapi import APIRouter, Depends, status

from app import config
from app.deps import UserContext, get_current_user, get_db
from app.schemas import ApiListResponse, ApiResponse, CommentCreate, CommentOut
from app.services import comment_service

router = APIRouter(prefix=f"{config.API_V1_PREFIX}/tickets", tags=["comments"])


@router.post(
    "/{ticket_no}/comments",
    response_model=ApiResponse[CommentOut],
    status_code=status.HTTP_201_CREATED,
    summary="Add a comment to a ticket (owner, Open status)",
)
def add_comment(
    ticket_no: str,
    payload: CommentCreate,
    current_user: UserContext = Depends(get_current_user),
    conn: sqlite3.Connection = Depends(get_db),
) -> ApiResponse[CommentOut]:
    comment = comment_service.add_comment(
        conn, current_user, ticket_no, payload.text
    )
    return ApiResponse(data=comment, message="Comment added")


@router.get(
    "/{ticket_no}/comments",
    response_model=ApiListResponse[CommentOut],
    response_model_exclude_none=True,
    summary="List comments on a ticket",
)
def list_comments(
    ticket_no: str,
    current_user: UserContext = Depends(get_current_user),
    conn: sqlite3.Connection = Depends(get_db),
) -> ApiListResponse[CommentOut]:
    comments = comment_service.list_comments(conn, current_user, ticket_no)
    return ApiListResponse(data=comments, count=len(comments))
