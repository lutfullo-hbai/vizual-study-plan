from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.infrastructure.db.session import get_db_session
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
    def __init__(self, results: list[FakeResult] | None = None) -> None:
        self._results = list(results or [])
        self._default = FakeResult(rows=[], scalar=1)

    async def execute(self, *_args: object, **_kwargs: object) -> FakeResult:
        if self._results:
            return self._results.pop(0)
        return self._default


@pytest.fixture()
def client() -> TestClient:
    async def override_db_session():
        yield FakeSession()

    app.dependency_overrides[get_db_session] = override_db_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def make_client(results: list[FakeResult]) -> TestClient:
    async def override_db_session():
        yield FakeSession(results)

    app.dependency_overrides[get_db_session] = override_db_session
    return TestClient(app)
