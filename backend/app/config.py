"""Application configuration constants.

Reads from environment variables where appropriate. Falls back to safe
demo defaults so the app boots out of the box. NEVER use the default
JWT_SECRET in production — set the DESKFLOW_JWT_SECRET env var.
"""

import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)

# --- Paths ---------------------------------------------------------------
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH: Path = _PROJECT_ROOT / "database" / "deskflow.db"

# --- HTTP / API surface --------------------------------------------------
API_V1_PREFIX: str = "/api/v1"
# Frontend dev server origin — lock CORS to this. Never use ["*"].
# Support both local development and Docker deployment
CORS_ORIGINS: list[str] = [
    "http://localhost:8080",
    "http://127.0.0.1:8080",
    "http://frontend",  # Docker service name
]

# --- Auth (docs/ARCHITECTURE.md AD-06) -----------------------------------
_DEFAULT_DEV_SECRET = "deskflow-dev-secret-change-me-in-production"
JWT_SECRET: str = os.environ.get("DESKFLOW_JWT_SECRET", _DEFAULT_DEV_SECRET)
JWT_ALGORITHM: str = "HS256"
JWT_EXPIRY_MINUTES: int = 15  # Sliding-window expiry refreshed per request.

if JWT_SECRET == _DEFAULT_DEV_SECRET:
    logger.warning(
        "Using built-in default JWT secret. Set DESKFLOW_JWT_SECRET before "
        "any non-demo deployment."
    )

# --- SLA / lifecycle (docs/BRD.txt FR-18, BR-TR-07) ----------------------
SLA_HOURS_BY_PRIORITY: dict[str, int] = {"P1": 2, "P2": 4, "P3": 8}
REOPEN_WINDOW_HOURS: int = 24
AUTO_CLOSE_AFTER_RESOLVED_HOURS: int = 24
UNASSIGNED_FLAG_MINUTES: int = 30
SLA_SCHEDULER_INTERVAL_SECONDS: int = 300  # NFR-03 — every 5 minutes.

# --- Dev tools -----------------------------------------------------------
# When true, exposes POST /dev/run-sla-scan so the demo can trigger the
# breach scan on demand instead of waiting 5 minutes.
DEV_MODE: bool = os.environ.get("DESKFLOW_DEV_MODE", "1") == "1"
