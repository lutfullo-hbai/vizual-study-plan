from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.application.use_cases.auth import AuthResult, AuthTokens
from app.domain.entities.auth import AuthUser
from app.domain.exceptions.auth import EmailAlreadyExistsError
from app.interfaces.http.dependencies import AuthUseCases, get_auth_use_cases
from app.main import app
from tests.conftest import FakeRedis


def make_auth_result() -> AuthResult:
    user = AuthUser(uuid4(), "learner@example.com", None, "Learner", "learner", True)
    return AuthResult(user, AuthTokens("access-token", "refresh-secret"))


def make_use_cases(register: SimpleNamespace | None = None) -> AuthUseCases:
    return AuthUseCases(
        register or SimpleNamespace(execute=AsyncMock(return_value=make_auth_result())),
        SimpleNamespace(execute=AsyncMock(return_value=make_auth_result())),
        SimpleNamespace(execute=AsyncMock(return_value=AuthTokens("new-access", "new-refresh"))),
        SimpleNamespace(execute=AsyncMock()),
    )


@pytest.fixture()
def client() -> TestClient:
    def provide_use_cases() -> AuthUseCases:
        return make_use_cases()

    app.dependency_overrides[get_auth_use_cases] = provide_use_cases
    with TestClient(app) as test_client:
        app.state.redis = FakeRedis()
        yield test_client
    app.dependency_overrides.clear()


def test_register_uses_http_only_cookie_for_refresh_token(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/register",
        headers={"Origin": "http://localhost:3000"},
        json={
            "email": "learner@example.com",
            "password": "secure-password",
            "display_name": "Learner",
        },
    )

    assert response.status_code == 201
    assert response.json()["access_token"] == "access-token"
    assert "refresh_token" not in response.json()
    cookie = response.headers["set-cookie"]
    assert "HttpOnly" in cookie
    assert "SameSite=lax" in cookie
    assert "Path=/api/v1/auth" in cookie


def test_refresh_rotates_cookie_and_returns_new_access_token(client: TestClient) -> None:
    client.cookies.set("refresh_token", "old-refresh")
    response = client.post(
        "/api/v1/auth/refresh", headers={"Origin": "http://localhost:3000"}
    )

    assert response.status_code == 200
    assert response.json()["access_token"] == "new-access"
    assert response.cookies["refresh_token"] == "new-refresh"


def test_refresh_requires_cookie(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/refresh", headers={"Origin": "http://localhost:3000"}
    )

    assert response.status_code == 401
    assert response.json()["code"] == "invalid_refresh_token"


def test_auth_rejects_untrusted_origin(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/login",
        headers={"Origin": "https://attacker.example"},
        json={"email": "learner@example.com", "password": "password"},
    )

    assert response.status_code == 403
    assert response.json()["code"] == "invalid_origin"


def test_auth_rejects_missing_origin(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "learner@example.com", "password": "password"},
    )

    assert response.status_code == 403
    assert response.json()["code"] == "invalid_origin"


def test_registration_rejects_blank_display_name(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/register",
        headers={"Origin": "http://localhost:3000"},
        json={
            "email": "learner@example.com",
            "password": "secure-password",
            "display_name": "   ",
        },
    )

    assert response.status_code == 422


def test_registration_conflict_uses_problem_response(client: TestClient) -> None:
    register = SimpleNamespace(execute=AsyncMock(side_effect=EmailAlreadyExistsError()))

    def provide_conflict_use_cases() -> AuthUseCases:
        return make_use_cases(register)

    app.dependency_overrides[get_auth_use_cases] = provide_conflict_use_cases
    response = client.post(
        "/api/v1/auth/register",
        headers={"Origin": "http://localhost:3000"},
        json={
            "email": "learner@example.com",
            "password": "secure-password",
            "display_name": "Learner",
        },
    )

    assert response.status_code == 409
    assert response.headers["content-type"].startswith("application/problem+json")
    assert response.json()["code"] == "email_already_exists"


def test_logout_clears_refresh_cookie(client: TestClient) -> None:
    client.cookies.set("refresh_token", "refresh-secret")
    response = client.post(
        "/api/v1/auth/logout", headers={"Origin": "http://localhost:3000"}
    )

    assert response.status_code == 204
    assert "max-age=0" in response.headers["set-cookie"].lower()
