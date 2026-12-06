from typing import Annotated

from fastapi import APIRouter, Depends, Response
from redis.asyncio import Redis
from redis.exceptions import RedisError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.session import get_db_session
from app.infrastructure.redis_client import get_redis_client
from app.interfaces.http.schemas.health import HealthResponse

router = APIRouter(tags=["health"])
DbSession = Annotated[AsyncSession, Depends(get_db_session)]
RedisClient = Annotated[Redis, Depends(get_redis_client)]


@router.get("/health/live", response_model=HealthResponse)
async def health_live() -> HealthResponse:
    return HealthResponse(status="ok")


@router.get(
    "/health/ready",
    response_model=HealthResponse,
    responses={503: {"model": HealthResponse}},
)
async def health_ready(
    session: DbSession,
    redis: RedisClient,
    response: Response,
) -> HealthResponse:
    try:
        await session.execute(text("SELECT 1"))
        await redis.ping()
    except (SQLAlchemyError, RedisError):
        response.status_code = 503
        return HealthResponse(status="not_ready")
    return HealthResponse(status="ready")
