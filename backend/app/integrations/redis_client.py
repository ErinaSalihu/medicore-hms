import json
from typing import Any

import redis.asyncio as aioredis

from app.config import settings

_redis: aioredis.Redis | None = None


async def get_redis() -> aioredis.Redis:
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(settings.redis_url, decode_responses=True)
    return _redis


async def redis_publish(channel: str, payload: dict[str, Any]) -> int:
    client = await get_redis()
    return await client.publish(channel, json.dumps(payload))


async def redis_cache_set(key: str, value: str, ttl_seconds: int | None = None) -> None:
    client = await get_redis()
    if ttl_seconds is not None:
        await client.setex(key, ttl_seconds, value)
    else:
        await client.set(key, value)


async def redis_cache_get(key: str) -> str | None:
    client = await get_redis()
    return await client.get(key)


async def redis_cache_delete(key: str) -> None:
    client = await get_redis()
    await client.delete(key)
