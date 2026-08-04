"""JWT token creation and decoding.

Thin wrapper around PyJWT so the rest of the codebase imports a stable
internal API rather than calling jwt.encode/decode directly.

Note: docs/ARCHITECTURE.md AD-06 calls for a 15-min *sliding* expiry,
but the demo currently uses a 15-min *absolute* expiry — the client
simply re-logs in when the token expires. True sliding would require
either token rotation via response headers or a refresh-token endpoint,
neither of which is in scope for the capstone demo.
"""

import logging
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt

from app import config
from app.exceptions import UnauthorizedError

logger = logging.getLogger(__name__)


def create_access_token(employee_id: str, role: str) -> str:
    """Mint a signed JWT containing the user's employeeId and role.

    Token expires after `config.JWT_EXPIRY_MINUTES` from issue time.
    """
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": employee_id,
        "role": role,
        "iat": int(now.timestamp()),
        "exp": int(
            (now + timedelta(minutes=config.JWT_EXPIRY_MINUTES)).timestamp()
        ),
    }
    return jwt.encode(payload, config.JWT_SECRET, algorithm=config.JWT_ALGORITHM)


def decode_access_token(token: str) -> dict[str, Any]:
    """Decode and verify a JWT. Raises UnauthorizedError on any failure.

    Both 'expired' and 'invalid' collapse to the same error message so
    the API never reveals whether a token was malformed or merely stale.
    """
    try:
        return jwt.decode(
            token, config.JWT_SECRET, algorithms=[config.JWT_ALGORITHM]
        )
    except jwt.ExpiredSignatureError as exc:
        raise UnauthorizedError("Token expired or invalid") from exc
    except jwt.InvalidTokenError as exc:
        raise UnauthorizedError("Token expired or invalid") from exc
