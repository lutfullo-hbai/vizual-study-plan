from typing import cast

from fastapi import Request
from redis.asyncio import Redis


def get_redis_client(request: Request) -> Redis:
    return cast(Redis, request.app.state.redis)
