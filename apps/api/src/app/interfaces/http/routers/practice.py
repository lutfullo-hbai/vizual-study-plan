from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.use_cases.practice import CheckPractice, GetPractice
from app.domain.exceptions.auth import InvalidAccessTokenError
from app.infrastructure.db.repositories.practice_repository import SqlAlchemyPracticeRepository
from app.infrastructure.db.session import get_db_session
from app.interfaces.http.dependencies import UserProfileUseCases, get_user_profile_use_cases
from app.interfaces.http.schemas.practice import (
    PracticeCheckOut,
    PracticeCheckRequest,
    PracticeTaskOut,
)

router = APIRouter(prefix="/api/v1", tags=["practice"])
DbSession = Annotated[AsyncSession, Depends(get_db_session)]
bearer_scheme = HTTPBearer(auto_error=False)
BearerCredentials = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)]
ProfileCases = Annotated[UserProfileUseCases, Depends(get_user_profile_use_cases)]


@router.get(
    "/tracks/{track_slug}/modules/{module_slug}/lessons/{lesson_slug}/practice",
    response_model=PracticeTaskOut,
)
async def get_practice(
    track_slug: str,
    module_slug: str,
    lesson_slug: str,
    session: DbSession,
) -> PracticeTaskOut:
    task = await GetPractice(SqlAlchemyPracticeRepository(session)).execute(
        track_slug, module_slug, lesson_slug
    )
    return PracticeTaskOut.model_validate(task, from_attributes=True)


@router.post("/practice-tasks/{task_id}/check", response_model=PracticeCheckOut)
async def check_practice(
    task_id: UUID,
    payload: PracticeCheckRequest,
    session: DbSession,
    credentials: BearerCredentials,
    profile_cases: ProfileCases,
) -> PracticeCheckOut:
    if credentials is None:
        raise InvalidAccessTokenError()
    await profile_cases.get_profile.execute(credentials.credentials)
    result = await CheckPractice(SqlAlchemyPracticeRepository(session)).execute(
        task_id, payload.results
    )
    return PracticeCheckOut.model_validate(result, from_attributes=True)
