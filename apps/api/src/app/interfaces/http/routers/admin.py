from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.domain.entities.auth import AuthUser
from app.domain.exceptions.auth import AdminAccessRequiredError, InvalidAccessTokenError
from app.interfaces.http.dependencies import (
    ContentImportUseCases,
    UserProfileUseCases,
    get_content_import_use_cases,
    get_user_profile_use_cases,
)
from app.interfaces.http.schemas.content_import import (
    ContentImportOut,
    ContentImportPageOut,
    ContentImportRequest,
)

router = APIRouter(prefix="/api/v1/admin/content", tags=["admin content"])
bearer_scheme = HTTPBearer(auto_error=False)
BearerCredentials = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)]
ImportCases = Annotated[ContentImportUseCases, Depends(get_content_import_use_cases)]
ProfileCases = Annotated[UserProfileUseCases, Depends(get_user_profile_use_cases)]
Limit = Annotated[int, Query(ge=1, le=100)]
Cursor = Annotated[UUID | None, Query()]
IdempotencyKey = Annotated[str, Header(alias="Idempotency-Key", min_length=8, max_length=128)]


async def _admin_user_id(credentials: BearerCredentials, use_cases: ProfileCases) -> UUID:
    if credentials is None:
        raise InvalidAccessTokenError()
    user: AuthUser = await use_cases.get_profile.execute(credentials.credentials)
    if user.role != "admin":
        raise AdminAccessRequiredError()
    return user.id


AdminUserId = Annotated[UUID, Depends(_admin_user_id)]


@router.post("/import", response_model=ContentImportOut)
async def import_content(
    payload: ContentImportRequest,
    requested_by: AdminUserId,
    idempotency_key: IdempotencyKey,
    use_cases: ImportCases,
) -> ContentImportOut:
    record = await use_cases.run_import.execute(payload.commit_sha, idempotency_key, requested_by)
    return ContentImportOut.model_validate(record, from_attributes=True)


@router.get("/imports", response_model=ContentImportPageOut)
async def list_content_imports(
    _user_id: AdminUserId,
    use_cases: ImportCases,
    cursor: Cursor = None,
    limit: Limit = 20,
) -> ContentImportPageOut:
    page = await use_cases.list_imports.execute(cursor, limit)
    return ContentImportPageOut(
        items=[
            ContentImportOut.model_validate(record, from_attributes=True) for record in page.items
        ],
        next_cursor=page.next_cursor,
    )
