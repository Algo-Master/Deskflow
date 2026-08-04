"""Background SLA scanner (NFR-03, BR-SLA-*, BR-TR-07).

Runs `sla_service.run_scan` every 5 minutes from a single asyncio task
launched by FastAPI's lifespan. Failures are logged but never kill the
task — the next tick simply tries again.

Also exposes a synchronous `run_scan_once()` so the dev-mode endpoint
in `main.py` can trigger the scan on demand without waiting 5 minutes.
"""

import asyncio
import logging

from app import config, db
from app.services import sla_service

logger = logging.getLogger(__name__)


async def sla_scheduler_loop() -> None:
    """Sleep, scan, repeat. Stops cleanly when the task is cancelled."""
    interval = config.SLA_SCHEDULER_INTERVAL_SECONDS
    logger.info("SLA scheduler started (interval=%ss)", interval)
    try:
        while True:
            try:
                await asyncio.sleep(interval)
                result = run_scan_once()
                if result["breachedFlagged"] or result["ticketsAutoClosed"]:
                    logger.info("SLA scan: %s", result)
            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception("SLA scan failed; will retry next tick")
    except asyncio.CancelledError:
        logger.info("SLA scheduler stopped")
        raise


def run_scan_once() -> dict[str, int]:
    """Open a short-lived connection, run the scan, close. Reused by the
    loop above and by the on-demand dev endpoint."""
    with db.connection() as conn:
        return sla_service.run_scan(conn)
