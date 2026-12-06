from pytest import MonkeyPatch
from redis.exceptions import RedisError

from app.interfaces.http import rate_limit
from tests.conftest import make_client


def test_general_rate_limit_returns_problem_after_limit(
    monkeypatch: MonkeyPatch,
) -> None:
    monkeypatch.setattr(rate_limit, "GENERAL_REQUEST_LIMIT", 1)
    monkeypatch.setattr(rate_limit, "_window_state", lambda: (1234, 60))
    with make_client([]) as client:
        first_response = client.get("/api/v1/tracks")
        limited_response = client.get("/api/v1/tracks")

    assert first_response.status_code == 200
    assert limited_response.status_code == 429
    assert limited_response.headers["content-type"].startswith("application/problem+json")
    assert limited_response.headers["retry-after"] == "60"
    assert "x-request-id" in limited_response.headers
    assert limited_response.json()["code"] == "rate_limit_exceeded"


def test_authentication_routes_use_the_lower_rate_limit(
    monkeypatch: MonkeyPatch,
) -> None:
    monkeypatch.setattr(rate_limit, "AUTH_REQUEST_LIMIT", 1)
    monkeypatch.setattr(rate_limit, "_window_state", lambda: (1234, 60))
    with make_client([]) as client:
        first_response = client.post("/api/v1/auth/login", json={})
        limited_response = client.post("/api/v1/auth/login", json={})

    assert first_response.status_code == 422
    assert limited_response.status_code == 429
    assert limited_response.json()["code"] == "rate_limit_exceeded"


def test_rate_limiter_fails_closed_when_redis_is_unavailable() -> None:
    with make_client([], redis_error=RedisError()) as client:
        response = client.get("/api/v1/tracks")

    assert response.status_code == 503
    assert response.json()["code"] == "rate_limit_unavailable"
