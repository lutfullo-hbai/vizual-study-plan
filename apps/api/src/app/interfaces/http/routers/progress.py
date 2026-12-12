from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.use_cases.progress import (
    GetUserProgress,
    GetUserStreak,
    ListUserAchievements,
    UpdateLessonProgress,
)
from app.domain.exceptions.auth import InvalidAccessTokenError
from app.infrastructure.db.repositories.progress_repository import SqlAlchemyProgressRepository
from app.infrastructure.db.session import get_db_session
from app.interfaces.http.dependencies import UserProfileUseCases, get_user_profile_use_cases
from app.interfaces.http.schemas.progress import (
    AchievementOut,
    LessonProgressOut,
    StreakOut,
    UpdateLessonProgressRequest,
    UserProgressOut,
)

router = APIRouter(prefix="/api/v1", tags=["progress"])
DbSession = Annotated[AsyncSession, Depends(get_db_session)]
bearer_scheme = HTTPBearer(auto_error=False)
BearerCredentials = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)]
ProfileCases = Annotated[UserProfileUseCases, Depends(get_user_profile_use_cases)]


async def _current_user_id(credentials: BearerCredentials, profile_cases: ProfileCases) -> UUID:
    if credentials is None:
        raise InvalidAccessTokenError()
    user = await profile_cases.get_profile.execute(credentials.credentials)
    return user.id


@router.get("/users/me/progress", response_model=UserProgressOut)
async def get_my_progress(
    session: DbSession,
    credentials: BearerCredentials,
    profile_cases: ProfileCases,
) -> UserProgressOut:
    user_id = await _current_user_id(credentials, profile_cases)
    progress = await GetUserProgress(SqlAlchemyProgressRepository(session)).execute(user_id)
    return UserProgressOut.model_validate(progress, from_attributes=True)


@router.put(
    "/tracks/{track_slug}/modules/{module_slug}/lessons/{lesson_slug}/progress",
    response_model=LessonProgressOut,
)
async def update_lesson_progress(
    track_slug: str,
    module_slug: str,
    lesson_slug: str,
    payload: UpdateLessonProgressRequest,
    session: DbSession,
    credentials: BearerCredentials,
    profile_cases: ProfileCases,
) -> LessonProgressOut:
    user_id = await _current_user_id(credentials, profile_cases)
    progress = await UpdateLessonProgress(SqlAlchemyProgressRepository(session)).execute(
        user_id,
        track_slug,
        module_slug,
        lesson_slug,
        status=payload.status,
        add_seconds=payload.time_spent_s,
        feynman_text=payload.feynman_text,
    )
    await session.commit()
    return LessonProgressOut.model_validate(progress, from_attributes=True)


@router.get("/users/me/streak", response_model=StreakOut)
async def get_my_streak(
    session: DbSession,
    credentials: BearerCredentials,
    profile_cases: ProfileCases,
) -> StreakOut:
    user_id = await _current_user_id(credentials, profile_cases)
    streak = await GetUserStreak(SqlAlchemyProgressRepository(session)).execute(user_id)
    return StreakOut.model_validate(streak, from_attributes=True)


@router.get("/users/me/achievements", response_model=list[AchievementOut])
async def list_my_achievements(
    session: DbSession,
    credentials: BearerCredentials,
    profile_cases: ProfileCases,
) -> list[AchievementOut]:
    user_id = await _current_user_id(credentials, profile_cases)
    achievements = await ListUserAchievements(SqlAlchemyProgressRepository(session)).execute(
        user_id
    )
    return [AchievementOut.model_validate(item, from_attributes=True) for item in achievements]
