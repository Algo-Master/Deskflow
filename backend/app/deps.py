"""FastAPI dependencies: DB session, current user, role guard.

These are the only places where the JWT bearer header is parsed and where
SQLite connections are bound to the request lifecycle. Routes consume
them via `Depends(...)`.
"""

import sqlite3
from dataclasses import dataclass
from typing import Iterator

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app import db, security
from app.exceptions import UnauthorizedError


@dataclass(frozen=True)
class UserContext:
    """Authenticated caller — extracted from the verified JWT claims."""

    employee_id: str
    role: str


# auto_error=False so we can raise our own typed errors rather than
# FastAPI's default 403 on a missing header.
_bearer_scheme = HTTPBearer(auto_error=False)


def get_db() -> Iterator[sqlite3.Connection]:
    """Yield a SQLite connection for one request, closing it afterwards."""
    conn = db.get_connection()
    try:
        yield conn
    finally:
        conn.close()


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
) -> UserContext:
    """Decode the Bearer token and return the caller's identity.

    Raises 401 if the header is missing, malformed, or the token cannot
    be verified.
    """
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Authorization header",
        )

    try:
        claims = security.decode_access_token(credentials.credentials)
    except UnauthorizedError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)
        ) from exc

    employee_id = claims.get("sub")
    role = claims.get("role")
    if not employee_id or not role:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Malformed token payload",
        )
    return UserContext(employee_id=employee_id, role=role)


def require_role(*roles: str):
    """Dependency factory: rejects callers whose role is not allowed.

    Usage:
        @router.post("/", dependencies=[Depends(require_role("Employee"))])

    Or as a named dependency to combine with get_current_user:

        def create_ticket(
            payload: TicketCreate,
            current_user: UserContext = Depends(get_current_user),
            _: None = Depends(require_role("Employee")),
        ): ...
    """
    allowed = set(roles)

    def _guard(user: UserContext = Depends(get_current_user)) -> None:
        if user.role not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )

    return _guard
