from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.use_cases.get_quiz import GetQuiz
from app.application.use_cases.submit_quiz_attempt import SubmitQuizAttempt
from app.domain.exceptions.auth import InvalidAccessTokenError
from app.infrastructure.db.repositories.quiz_repository import SqlAlchemyQuizRepository
from app.infrastructure.db.session import get_db_session
from app.interfaces.http.dependencies import UserProfileUseCases, get_user_profile_use_cases
from app.interfaces.http.schemas.quiz import QuizAttemptOut, QuizAttemptRequest, QuizOut

router = APIRouter(prefix="/api/v1", tags=["quiz"])
DbSession = Annotated[AsyncSession, Depends(get_db_session)]
bearer_scheme = HTTPBearer(auto_error=False)
BearerCredentials = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)]
ProfileCases = Annotated[UserProfileUseCases, Depends(get_user_profile_use_cases)]


@router.get(
    "/tracks/{track_slug}/modules/{module_slug}/lessons/{lesson_slug}/quiz",
    response_model=QuizOut,
)
async def get_quiz(
    track_slug: str,
    module_slug: str,
    lesson_slug: str,
    session: DbSession,
) -> QuizOut:
    quiz = await GetQuiz(SqlAlchemyQuizRepository(session)).execute(
        track_slug, module_slug, lesson_slug
    )
    return QuizOut.model_validate(quiz, from_attributes=True)


@router.post(
    "/quizzes/{quiz_id}/attempts",
    response_model=QuizAttemptOut,
    status_code=status.HTTP_201_CREATED,
)
async def submit_quiz_attempt(
    quiz_id: UUID,
    payload: QuizAttemptRequest,
    session: DbSession,
    credentials: BearerCredentials,
    profile_cases: ProfileCases,
) -> QuizAttemptOut:
    if credentials is None:
        raise InvalidAccessTokenError()
    user = await profile_cases.get_profile.execute(credentials.credentials)
    attempt = await SubmitQuizAttempt(SqlAlchemyQuizRepository(session)).execute(
        user.id, quiz_id, payload.answers
    )
    await session.commit()
    return QuizAttemptOut.model_validate(attempt, from_attributes=True)
