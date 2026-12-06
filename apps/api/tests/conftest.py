from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pytest
from fastapi.testclient import TestClient
from redis.exceptions import RedisError
from sqlalchemy.exc import SQLAlchemyError

from app.infrastructure.db.session import get_db_session
from app.infrastructure.redis_client import get_redis_client
from app.main import app


@dataclass
class FakeResult:
    rows: list[Any]
    scalar: Any = None

    def all(self) -> list[Any]:
        return self.rows

    def scalar_one_or_none(self) -> Any:
        return self.scalar


class FakeSession:
    def __init__(
        self,
        results: list[FakeResult] | None = None,
        execute_error: SQLAlchemyError | None = None,
    ) -> None:
        self._results = list(results or [])
        self._default = FakeResult(rows=[], scalar=1)
        self._execute_error = execute_error

    async def execute(self, *_args: object, **_kwargs: object) -> FakeResult:
        if self._execute_error is not None:
            raise self._execute_error
        if self._results:
            return self._results.pop(0)
        return self._default


class FakeRedis:
    def __init__(self, ping_error: RedisError | None = None) -> None:
        self._ping_error = ping_error

    async def ping(self) -> bool:
        if self._ping_error is not None:
            raise self._ping_error
        return True

    async def aclose(self) -> None:
        return None


@pytest.fixture()
def client() -> TestClient:
    async def override_db_session():
        yield FakeSession()

    async def override_redis_client():
        yield FakeRedis()

    app.dependency_overrides[get_db_session] = override_db_session
    app.dependency_overrides[get_redis_client] = override_redis_client
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def make_client(
    results: list[FakeResult],
    *,
    db_error: SQLAlchemyError | None = None,
    redis_error: RedisError | None = None,
) -> TestClient:
    async def override_db_session():
        yield FakeSession(results, execute_error=db_error)

    async def override_redis_client():
        yield FakeRedis(ping_error=redis_error)

    app.dependency_overrides[get_db_session] = override_db_session
    app.dependency_overrides[get_redis_client] = override_redis_client
    return TestClient(app)
