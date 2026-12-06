from fastapi.testclient import TestClient
from redis.exceptions import RedisError
from sqlalchemy.exc import SQLAlchemyError

from tests.conftest import make_client


def test_health_live(client: TestClient) -> None:
    response = client.get("/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_live_does_not_depend_on_database_or_redis() -> None:
    client = make_client(
        [],
        db_error=SQLAlchemyError("database unavailable"),
        redis_error=RedisError("redis unavailable"),
    )
    response = client.get("/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_ready(client: TestClient) -> None:
    response = client.get("/api/v1/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_health_ready_reports_database_failure() -> None:
    client = make_client([], db_error=SQLAlchemyError("database unavailable"))
    response = client.get("/health/ready")

    assert response.status_code == 503
    assert response.json() == {"status": "not_ready"}


def test_health_ready_reports_redis_failure() -> None:
    client = make_client([], redis_error=RedisError("redis unavailable"))
    response = client.get("/health/ready")

    assert response.status_code == 503
    assert response.json() == {"status": "not_ready"}
