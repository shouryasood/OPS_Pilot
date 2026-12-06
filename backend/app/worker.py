"""Small Redis-backed worker for local job-queue validation."""

import asyncio
import json

import structlog

from app.config import get_settings
from app.logging_config import configure_logging
from app.queue import redis_client

configure_logging(get_settings().log_level)
logger = structlog.get_logger("opspilot.worker")


async def main() -> None:
    client = redis_client()
    logger.info("worker_started", queue="opspilot:jobs")
    try:
        while True:
            item = await client.blpop("opspilot:jobs", timeout=5)
            if item is None:
                continue
            _, raw_job = item
            job = json.loads(raw_job)
            event = (
                "investigation_task_received"
                if job.get("type") == "investigate"
                else "job_processed"
            )
            logger.info(
                event,
                job_id=job.get("id"),
                incident_id=job.get("incident_id"),
                job_type=job.get("type"),
            )
    finally:
        await client.aclose()


if __name__ == "__main__":
    asyncio.run(main())
