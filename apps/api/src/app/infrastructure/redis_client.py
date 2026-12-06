from collections.abc import AsyncIterator

from redis.asyncio import Redis

from app.core.config import settings


async def get_redis_client() -> AsyncIterator[Redis]:
    client = Redis.from_url(settings.redis_url)
    try:
        yield client
    finally:
        await client.aclose()
