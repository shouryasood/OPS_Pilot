"""Redis queue producer helpers."""

import json
from uuid import uuid4

from redis.asyncio import Redis

from app.config import get_settings


def redis_client() -> Redis:
    return Redis.from_url(get_settings().redis_url, decode_responses=True)


async def ping_queue() -> None:
    client = redis_client()
    try:
        await client.ping()
    finally:
        await client.aclose()


async def enqueue_probe() -> str:
    job_id = str(uuid4())
    client = redis_client()
    try:
        await client.rpush("opspilot:jobs", json.dumps({"id": job_id, "type": "probe"}))
    finally:
        await client.aclose()
    return job_id


async def enqueue_investigation(
    investigation_id: str, incident_id: str
) -> bool:
    """Atomically enqueue one investigation job per stable investigation ID."""
    job = json.dumps(
        {
            "id": investigation_id,
            "incident_id": incident_id,
            "type": "investigate",
        }
    )
    # SET NX and RPUSH execute atomically, so webhook retries cannot enqueue
    # the same durable investigation more than once.
    script = (
        "local added = redis.call('SET', KEYS[1], 'queued', 'NX', 'EX', 2592000); "
        "if added then redis.call('RPUSH', KEYS[2], ARGV[1]); return 1 end; "
        "return 0"
    )
    client = redis_client()
    try:
        result = await client.eval(
            script,
            2,
            f"opspilot:investigation:{investigation_id}",
            "opspilot:jobs",
            job,
        )
        return bool(result)
    finally:
        await client.aclose()
