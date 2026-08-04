"""Auth use cases: register, request OTP, verify OTP.

Owns the rules in BRD §3 FR-01..FR-02:
  * Self-register with employee ID + name + email + mobile + role.
  * Email + OTP login (any 4-digit number is accepted — mock).

All inbound emails are normalised to lower-case so duplicates can't sneak
in via case variation (the schema's UNIQUE(email) is case-sensitive).
"""

import sqlite3

from app import security
from app.exceptions import ConflictError, NotFoundError, UnauthorizedError
from app.repositories import user_repo
from app.schemas import (
    OtpRequestedResponse,
    RegisterRequest,
    UserPublic,
    VerifyOtpResponse,
)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def register(conn: sqlite3.Connection, payload: RegisterRequest) -> UserPublic:
    """Create a new user account.

    Raises ConflictError (409) if the employeeId or email is already
    taken. Two layers of defence: a pre-check for nice error messages,
    plus an IntegrityError handler to plug the rare race window.
    """
    email = payload.email.lower()

    if user_repo.find_by_employee_id(conn, payload.employeeId):
        raise ConflictError("Employee ID already registered")
    if user_repo.find_by_email(conn, email):
        raise ConflictError("Email already registered")

    try:
        with conn:
            row = user_repo.insert(
                conn,
                employee_id=payload.employeeId,
                name=payload.name,
                email=email,
                mobile=payload.mobile,
                role=payload.role,
            )
    except sqlite3.IntegrityError as exc:
        # Race: another request inserted between the pre-check and ours.
        raise ConflictError("Employee ID or email already registered") from exc

    return _row_to_public(row)


def request_otp(conn: sqlite3.Connection, email: str) -> OtpRequestedResponse:
    """Verify the email exists. No OTP is actually generated (mock).

    Returns 404 with the spec-mandated nudge to register. Yes, this
    leaks whether an email is registered — that's intentional UX from
    docs/API_SPECIFICATION.md §5.1.
    """
    normalised = email.lower()
    if not user_repo.find_by_email(conn, normalised):
        raise NotFoundError("Email not found. Please register first")
    return OtpRequestedResponse(message=f"OTP sent to {normalised}")


def verify_otp(
    conn: sqlite3.Connection, email: str, otp: str
) -> VerifyOtpResponse:
    """Issue a JWT once we've checked the email exists.

    The 4-digit format of `otp` is enforced by the Pydantic schema. We
    don't store or compare a real OTP — any 4-digit number is accepted
    (BRD FR-02, AD-07). For an unknown email we deliberately return the
    same "Invalid OTP" 401 used for bad OTPs, so this endpoint can't be
    used to enumerate registered addresses.
    """
    row = user_repo.find_by_email(conn, email.lower())
    if not row:
        raise UnauthorizedError("Invalid OTP")

    token = security.create_access_token(
        employee_id=row["employee_id"], role=row["role"]
    )
    return VerifyOtpResponse(token=token, user=_row_to_public(row))


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _row_to_public(row: sqlite3.Row) -> UserPublic:
    """Translate a snake_case users row into the camelCase API model."""
    return UserPublic(
        employeeId=row["employee_id"],
        name=row["name"],
        email=row["email"],
        role=row["role"],
    )
