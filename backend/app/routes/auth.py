"""Auth routes (Phase 3) — public.

Endpoints (docs/API_SPECIFICATION.md §5.1):
    POST /api/v1/auth/register     — public
    POST /api/v1/auth/login        — public (request OTP)
    POST /api/v1/auth/verify-otp   — public (returns JWT)
"""

import sqlite3

from fastapi import APIRouter, Depends, status

from app import config
from app.deps import get_db
from app.schemas import (
    ApiResponse,
    LoginRequest,
    OtpRequestedResponse,
    RegisterRequest,
    UserPublic,
    VerifyOtpRequest,
    VerifyOtpResponse,
)
from app.services import auth_service

router = APIRouter(prefix=f"{config.API_V1_PREFIX}/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=ApiResponse[UserPublic],
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
def register(
    payload: RegisterRequest,
    conn: sqlite3.Connection = Depends(get_db),
) -> ApiResponse[UserPublic]:
    user = auth_service.register(conn, payload)
    return ApiResponse(data=user, message="Registration successful")


@router.post(
    "/login",
    response_model=ApiResponse[OtpRequestedResponse],
    summary="Request a mock OTP for an email",
)
def request_otp(
    payload: LoginRequest,
    conn: sqlite3.Connection = Depends(get_db),
) -> ApiResponse[OtpRequestedResponse]:
    result = auth_service.request_otp(conn, payload.email)
    return ApiResponse(data=result, message="OTP generated")


@router.post(
    "/verify-otp",
    response_model=ApiResponse[VerifyOtpResponse],
    summary="Verify OTP and obtain a JWT",
)
def verify_otp(
    payload: VerifyOtpRequest,
    conn: sqlite3.Connection = Depends(get_db),
) -> ApiResponse[VerifyOtpResponse]:
    result = auth_service.verify_otp(conn, payload.email, payload.otp)
    return ApiResponse(data=result, message="Login successful")
