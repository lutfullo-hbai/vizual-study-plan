import hashlib
import time
from collections.abc import Awaitable, Callable
from typing import Any, cast

import structlog
from fastapi import Request
from redis.exceptions import RedisError
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from app.infrastructure.redis_client import get_redis_client
from app.interfaces.http.middleware import problem

WINDOW_SECONDS = 60
GENERAL_REQUEST_LIMIT = 60
AUTH_REQUEST_LIMIT = 10
AUTH_LIMIT_PATHS = frozenset(
    {
        "/api/v1/auth/register",
        "/api/v1/auth/login",
        "/api/v1/auth/refresh",
    }
)
HEALTH_PATHS = frozenset(
    {
        "/health/live",
        "/health/ready",
        "/api/v1/health/live",
        "/api/v1/health/ready",
    }
)
RATE_LIMIT_SCRIPT = """
local count = redis.call("INCR", KEYS[1])
if count == 1 then
    redis.call("EXPIRE", KEYS[1], ARGV[1])
end
return count
"""


def _window_state() -> tuple[int, int]:
    now = int(time.time())
    return now // WINDOW_SECONDS, WINDOW_SECONDS - now % WINDOW_SECONDS


def _rate_limit(request: Request) -> tuple[str, int] | None:
    path = request.url.path
    if request.method == "OPTIONS" or path in HEALTH_PATHS or not path.startswith("/api/v1/"):
        return None
    if request.method == "POST" and path in AUTH_LIMIT_PATHS:
        return "auth", AUTH_REQUEST_LIMIT
    return "general", GENERAL_REQUEST_LIMIT


def _rate_limit_key(request: Request, scope: str, window: int) -> str:
    client_ip = request.client.host if request.client is not None else "unknown"
    client_hash = hashlib.sha256(client_ip.encode()).hexdigest()
    return f"visual-academy:rate-limit:{scope}:{client_hash}:{window}"


async def _increment_counter(request: Request, key: str, ttl: int) -> int:
    result: Any = await cast(
        Awaitable[Any],
        get_redis_client(request).eval(RATE_LIMIT_SCRIPT, 1, key, str(ttl)),
    )
    if not isinstance(result, int) or isinstance(result, bool):
        raise RedisError("Unexpected response from Redis rate-limit counter.")
    return result


def _error_response(
    request: Request,
    *,
    status: int,
    title: str,
    detail: str,
    code: str,
) -> Response:
    return problem(
        status=status,
        title=title,
        detail=detail,
        code=code,
        request_id=request.state.request_id,
    )


class RedisRateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        policy = _rate_limit(request)
        if policy is None:
            return await call_next(request)
        return await self._process(request, call_next, policy)

    async def _process(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
        policy: tuple[str, int],
    ) -> Response:
        scope, limit = policy
        window, ttl = _window_state()
        count = await self._counter_or_failure(request, scope, window, ttl)
        if isinstance(count, Response):
            return count
        if count > limit:
            response = _error_response(
                request,
                status=429,
                title="Too Many Requests",
                detail="The request limit for this address has been exceeded.",
                code="rate_limit_exceeded",
            )
            response.headers["Retry-After"] = str(ttl)
        else:
            response = await call_next(request)
        self._set_rate_limit_headers(response, limit, count, ttl)
        return response

    async def _counter_or_failure(
        self, request: Request, scope: str, window: int, ttl: int
    ) -> int | Response:
        try:
            return await _increment_counter(request, _rate_limit_key(request, scope, window), ttl)
        except RedisError as exc:
            structlog.get_logger().error(
                "rate_limit_redis_unavailable", error_type=type(exc).__name__
            )
            return _error_response(
                request,
                status=503,
                title="Rate limiting unavailable",
                detail="Request processing is temporarily unavailable.",
                code="rate_limit_unavailable",
            )

    @staticmethod
    def _set_rate_limit_headers(response: Response, limit: int, count: int, ttl: int) -> None:
        response.headers["X-RateLimit-Limit"] = str(limit)
        response.headers["X-RateLimit-Remaining"] = str(max(0, limit - count))
        response.headers["X-RateLimit-Reset"] = str(ttl)
