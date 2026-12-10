from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from redis.asyncio import Redis

from app.core.config import settings
from app.core.logging import configure_logging
from app.interfaces.http.api import register_routers
from app.interfaces.http.middleware import RequestContextMiddleware, register_exception_handlers
from app.interfaces.http.rate_limit import RedisRateLimitMiddleware
from app.interfaces.http.routers.health import router as health_router

configure_logging(settings.log_level)


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    redis_client = Redis.from_url(settings.redis_url)
    application.state.redis = redis_client
    try:
        yield
    finally:
        await redis_client.aclose()
        arq_pool = getattr(application.state, "arq_pool", None)
        if arq_pool is not None:
            await arq_pool.close(close_connection_pool=True)


app = FastAPI(title="Visual Academy API", version="0.1.0", lifespan=lifespan)

app.add_middleware(RedisRateLimitMiddleware)
app.add_middleware(RequestContextMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)
register_routers(app)
app.include_router(health_router, prefix="/api/v1")
