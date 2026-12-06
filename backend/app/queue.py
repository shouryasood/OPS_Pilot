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
