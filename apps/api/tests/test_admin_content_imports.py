from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.application.dto.import_history import ContentImportPage, ContentImportRecord
from app.application.use_cases.list_content_imports import ListContentImports
from app.domain.entities.auth import AuthUser
from app.domain.exceptions.import_history import (
    ContentImportConflictError,
    ContentImportFailedError,
)
from app.interfaces.http.dependencies import (
    get_content_import_use_cases,
    get_user_profile_use_cases,
)
from app.main import app
from tests.conftest import FakeRedis


def _record(status: str = "succeeded") -> ContentImportRecord:
    return ContentImportRecord(
        uuid4(),
        uuid4(),
        "a" * 40,
        status,
        {"created": 2, "updated": 1},
        datetime.now(UTC),
        datetime.now(UTC),
    )


@pytest.fixture()
def admin_client():
    user = AuthUser(uuid4(), "admin@example.com", None, "Admin", "admin", True)
    profile_cases = SimpleNamespace(
        get_profile=SimpleNamespace(execute=AsyncMock(return_value=user))
    )
    record = _record()
    import_cases = SimpleNamespace(
        run_import=SimpleNamespace(execute=AsyncMock(return_value=record)),
        list_imports=SimpleNamespace(
            execute=AsyncMock(return_value=ContentImportPage([record], None))
        ),
    )
    app.dependency_overrides[get_user_profile_use_cases] = lambda: profile_cases
    app.dependency_overrides[get_content_import_use_cases] = lambda: import_cases
    try:
        with TestClient(app) as client:
            app.state.redis = FakeRedis()
            yield client, profile_cases, import_cases, record
    finally:
        app.dependency_overrides.clear()


def test_admin_can_import_content_and_records_idempotency_key(admin_client) -> None:
    client, profile_cases, import_cases, record = admin_client

    response = client.post(
        "/api/v1/admin/content/import",
        headers={"Authorization": "Bearer admin-token", "Idempotency-Key": "request-123"},
        json={"commit_sha": "a" * 40},
    )

    assert response.status_code == 200
    assert response.json()["id"] == str(record.id)
    import_cases.run_import.execute.assert_awaited_once_with(
        "a" * 40, "request-123", profile_cases.get_profile.execute.return_value.id
    )
    import_cases.run_import.execute.side_effect = ContentImportConflictError("Import is running.")
    conflict = client.post(
        "/api/v1/admin/content/import",
        headers={"Authorization": "Bearer admin-token", "Idempotency-Key": "request-123"},
        json={"commit_sha": "a" * 40},
    )
    assert conflict.status_code == 409
    assert conflict.headers["content-type"].startswith("application/problem+json")
    assert conflict.json()["code"] == "content_import_conflict"
    import_cases.run_import.execute.side_effect = ContentImportFailedError(
        record.id, "The content source is invalid."
    )
    failed = client.post(
        "/api/v1/admin/content/import",
        headers={"Authorization": "Bearer admin-token", "Idempotency-Key": "request-456"},
        json={"commit_sha": "b" * 64},
    )
    assert failed.status_code == 422
    assert failed.json()["code"] == "content_import_failed"


@pytest.mark.parametrize(
    ("token", "role", "status"), [(None, "admin", 401), ("learner-token", "learner", 403)]
)
def test_admin_routes_reject_missing_auth_and_non_admin(admin_client, token, role, status) -> None:
    client, profile_cases, _, _ = admin_client
    profile_cases.get_profile.execute.return_value = AuthUser(
        uuid4(), "user@example.com", None, "User", role, True
    )
    headers = {} if token is None else {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/admin/content/imports", headers=headers)

    assert response.status_code == status
    if status == 403:
        assert response.json()["code"] == "admin_access_required"


@pytest.mark.parametrize(
    ("headers", "commit_sha"),
    [
        (
            {"Authorization": "Bearer admin-token", "Idempotency-Key": "request-123"},
            "not-a-sha",
        ),
        ({"Authorization": "Bearer admin-token"}, "b" * 64),
    ],
)
def test_admin_import_validates_commit_sha_and_required_header(
    admin_client, headers, commit_sha
) -> None:
    client, _, import_cases, _ = admin_client

    response = client.post(
        "/api/v1/admin/content/import", headers=headers, json={"commit_sha": commit_sha}
    )

    assert response.status_code == 422
    import_cases.run_import.execute.assert_not_awaited()


def test_admin_can_list_import_history_with_cursor_page(admin_client) -> None:
    client, profile_cases, import_cases, record = admin_client
    cursor = uuid4()
    import_cases.list_imports.execute.return_value = ContentImportPage([record], str(cursor))

    response = client.get(
        f"/api/v1/admin/content/imports?cursor={cursor}&limit=5",
        headers={"Authorization": "Bearer admin-token"},
    )

    assert response.status_code == 200
    assert response.json()["next_cursor"] == str(cursor)
    assert response.json()["items"][0]["id"] == str(record.id)
    import_cases.list_imports.execute.assert_awaited_once_with(cursor, 5)


@pytest.mark.asyncio
async def test_list_imports_use_case_returns_repository_page() -> None:
    page = ContentImportPage([], None)
    history = SimpleNamespace(list_imports=AsyncMock(return_value=page))

    assert await ListContentImports(history).execute(None, 20) == page
