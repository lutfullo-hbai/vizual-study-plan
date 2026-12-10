from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.quiz import QuizDetail, QuizOptionOut, QuizQuestionOut
from app.domain.exceptions.catalog import CatalogNotFoundError
from app.infrastructure.db.models import (
    Lesson,
    Module,
    Question,
    QuestionOption,
    Quiz,
    Track,
)


class SqlAlchemyQuizRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_quiz_for_lesson(
        self, track_slug: str, module_slug: str, lesson_slug: str
    ) -> QuizDetail:
        lesson_id = await self._session.scalar(
            select(Lesson.id)
            .join(Module, Module.id == Lesson.module_id)
            .join(Track, Track.id == Module.track_id)
            .where(
                Track.slug == track_slug,
                Track.is_published.is_(True),
                Track.deleted_at.is_(None),
                Module.slug == module_slug,
                Module.is_published.is_(True),
                Module.deleted_at.is_(None),
                Lesson.slug == lesson_slug,
                Lesson.is_published.is_(True),
                Lesson.deleted_at.is_(None),
            )
        )
        if lesson_id is None:
            raise CatalogNotFoundError("lesson", lesson_slug)

        quiz = await self._session.scalar(select(Quiz).where(Quiz.lesson_id == lesson_id))
        if quiz is None:
            raise CatalogNotFoundError("quiz", lesson_slug)

        questions = await self._session.scalars(
            select(Question)
            .where(Question.quiz_id == quiz.id)
            .order_by(Question.order_no, Question.id)
        )
        question_outs: list[QuizQuestionOut] = []
        for question in questions:
            options = await self._session.scalars(
                select(QuestionOption)
                .where(QuestionOption.question_id == question.id)
                .order_by(QuestionOption.order_no, QuestionOption.id)
            )
            question_outs.append(
                QuizQuestionOut(
                    id=str(question.id),
                    type=question.type,
                    prompt=question.prompt,
                    options=[
                        QuizOptionOut(id=str(option.id), text=option.text) for option in options
                    ],
                )
            )
        return QuizDetail(
            id=str(quiz.id),
            lesson_slug=lesson_slug,
            pass_score=quiz.pass_score,
            questions=question_outs,
        )
