from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.domain.entities.auth import AuthUser
from app.domain.exceptions.auth import InvalidAccessTokenError
from app.interfaces.http.dependencies import (
    UserProfileUseCases,
    get_user_profile_use_cases,
)
from app.main import app
from tests.conftest import FakeRedis


def make_profile_use_cases(user: AuthUser) -> UserProfileUseCases:
    return UserProfileUseCases(
        get_profile=SimpleNamespace(execute=AsyncMock(return_value=user)),
        update_profile=SimpleNamespace(execute=AsyncMock(return_value=user)),
    )


@pytest.fixture()
def profile_client() -> tuple[TestClient, UserProfileUseCases]:
    user = AuthUser(
        uuid4(),
        "learner@example.com",
        "sensitive-password-hash",
        "Learner",
        "learner",
        True,
    )
    use_cases = make_profile_use_cases(user)

    def provide_use_cases() -> UserProfileUseCases:
        return use_cases

    app.dependency_overrides[get_user_profile_use_cases] = provide_use_cases
    with TestClient(app) as test_client:
        app.state.redis = FakeRedis()
        yield test_client, use_cases
    app.dependency_overrides.clear()


def test_get_profile_requires_bearer_token(
    profile_client: tuple[TestClient, UserProfileUseCases],
) -> None:
    client, _ = profile_client
    response = client.get("/api/v1/users/me")

    assert response.status_code == 401
    assert response.json()["code"] == "invalid_access_token"


def test_get_profile_returns_only_public_user_fields(
    profile_client: tuple[TestClient, UserProfileUseCases],
) -> None:
    client, use_cases = profile_client
    response = client.get(
        "/api/v1/users/me", headers={"Authorization": "Bearer valid-access-token"}
    )

    assert response.status_code == 200
    assert response.json()["email"] == "learner@example.com"
    assert response.json()["locale"] == "uz"
    assert response.json()["daily_goal_lessons"] == 1
    assert "password_hash" not in response.json()
    use_cases.get_profile.execute.assert_awaited_once_with("valid-access-token")


def test_update_profile_changes_locale_and_daily_goal(
    profile_client: tuple[TestClient, UserProfileUseCases],
) -> None:
    client, use_cases = profile_client
    user = replace(
        use_cases.get_profile.execute.return_value,
        display_name="Learner 2",
        locale="en",
        daily_goal_lessons=3,
    )
    use_cases.update_profile.execute.return_value = user
    response = client.patch(
        "/api/v1/users/me",
        headers={"Authorization": "Bearer valid-access-token"},
        json={"display_name": " Learner 2 ", "locale": "en", "daily_goal_lessons": 3},
    )

    assert response.status_code == 200
    assert response.json()["display_name"] == "Learner 2"
    assert response.json()["locale"] == "en"
    assert response.json()["daily_goal_lessons"] == 3
    use_cases.update_profile.execute.assert_awaited_once_with(
        "valid-access-token",
        display_name="Learner 2",
        locale="en",
        daily_goal_lessons=3,
    )


def test_update_profile_rejects_non_positive_daily_goal(
    profile_client: tuple[TestClient, UserProfileUseCases],
) -> None:
    client, _ = profile_client
    response = client.patch(
        "/api/v1/users/me",
        headers={"Authorization": "Bearer valid-access-token"},
        json={"daily_goal_lessons": 0},
    )

    assert response.status_code == 422


@pytest.mark.parametrize("payload", [{}, {"display_name": " \t "}])
def test_update_profile_rejects_empty_or_blank_patch(
    profile_client: tuple[TestClient, UserProfileUseCases],
    payload: dict[str, str],
) -> None:
    client, _ = profile_client
    response = client.patch(
        "/api/v1/users/me",
        headers={"Authorization": "Bearer valid-access-token"},
        json=payload,
    )

    assert response.status_code == 422


def test_get_profile_maps_invalid_access_token(
    profile_client: tuple[TestClient, UserProfileUseCases],
) -> None:
    client, use_cases = profile_client
    use_cases.get_profile.execute.side_effect = InvalidAccessTokenError()
    response = client.get(
        "/api/v1/users/me", headers={"Authorization": "Bearer invalid-token"}
    )

    assert response.status_code == 401
    assert response.headers["content-type"].startswith("application/problem+json")
