from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.use_cases.get_quiz import GetQuiz
from app.infrastructure.db.repositories.quiz_repository import SqlAlchemyQuizRepository
from app.infrastructure.db.session import get_db_session
from app.interfaces.http.schemas.quiz import QuizOut

router = APIRouter(prefix="/api/v1", tags=["quiz"])
DbSession = Annotated[AsyncSession, Depends(get_db_session)]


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
