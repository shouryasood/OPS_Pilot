"""Small Redis-backed worker for local job-queue validation."""

import asyncio
import json
from uuid import UUID

import structlog

from app.config import get_settings
from app.investigation import process_investigation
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
            if job.get("type") == "investigate":
                try:
                    await process_investigation(
                        UUID(job["id"]), UUID(job["incident_id"])
                    )
                    logger.info(
                        "investigation_task_finished",
                        job_id=job.get("id"),
                        incident_id=job.get("incident_id"),
                    )
                except Exception as exc:
                    logger.exception(
                        "investigation_task_crashed",
                        job_id=job.get("id"),
                        error_type=type(exc).__name__,
                    )
            else:
                logger.info(
                    "job_processed",
                    job_id=job.get("id"),
                    job_type=job.get("type"),
                )
    finally:
        await client.aclose()


if __name__ == "__main__":
    asyncio.run(main())
