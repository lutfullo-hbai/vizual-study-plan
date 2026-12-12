from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.quiz import (
    QuizAttemptOut,
    QuizAttemptResultItem,
    QuizDetail,
    QuizOptionOut,
    QuizQuestionOut,
)
from app.application.use_cases.achievements import earned_codes
from app.application.use_cases.quiz_scoring import AnswerKey, QuestionScore, score_answers
from app.domain.exceptions.catalog import CatalogNotFoundError
from app.infrastructure.db.models import (
    Lesson,
    Module,
    Question,
    QuestionOption,
    Quiz,
    QuizAttempt,
    ReviewCard,
    Track,
)
from app.infrastructure.db.repositories.achievement_awards import award_achievements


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

    async def submit_attempt(
        self,
        user_id: UUID,
        quiz_id: UUID,
        answers: dict[str, str | list[str]],
    ) -> QuizAttemptOut:
        quiz = await self._session.get(Quiz, quiz_id)
        if quiz is None:
            raise CatalogNotFoundError("quiz", str(quiz_id))

        questions = list(
            await self._session.scalars(
                select(Question)
                .where(Question.quiz_id == quiz.id)
                .order_by(Question.order_no, Question.id)
            )
        )
        keys: list[AnswerKey] = []
        explanations: dict[str, str] = {}
        for question in questions:
            options = await self._session.scalars(
                select(QuestionOption)
                .where(QuestionOption.question_id == question.id)
                .order_by(QuestionOption.order_no, QuestionOption.id)
            )
            correct_ids = tuple(str(option.id) for option in options if option.is_correct)
            acceptable: tuple[str, ...] = ()
            if question.type == "short_text":
                raw_answer = question.payload.get("answer")
                raw_accepted = question.payload.get("accepted")
                collected: list[str] = []
                if isinstance(raw_answer, str):
                    collected.append(raw_answer)
                if isinstance(raw_accepted, list):
                    collected.extend(item for item in raw_accepted if isinstance(item, str))
                acceptable = tuple(collected)
            keys.append(
                AnswerKey(
                    question_id=str(question.id),
                    type=question.type,
                    correct_option_ids=correct_ids,
                    acceptable_answers=acceptable,
                )
            )
            explanations[str(question.id)] = question.explanation

        correct_count, scored = score_answers(keys, dict(answers))
        total_count = len(keys)
        score = round(correct_count * 100 / total_count) if total_count else 0

        attempt = QuizAttempt(
            user_id=user_id,
            quiz_id=quiz.id,
            score=score,
            answers=dict(answers),
        )
        self._session.add(attempt)
        await self._session.flush()
        await self._ensure_review_cards(user_id, scored)
        if score >= quiz.pass_score:
            passed_count = await self._session.scalar(
                select(func.count(QuizAttempt.id))
                .join(Quiz, Quiz.id == QuizAttempt.quiz_id)
                .where(
                    QuizAttempt.user_id == user_id,
                    QuizAttempt.score >= Quiz.pass_score,
                )
            )
            await award_achievements(
                self._session,
                user_id,
                earned_codes(
                    completed_lessons=0,
                    passed_quizzes=int(passed_count or 0),
                    streak_current=0,
                ),
            )

        return QuizAttemptOut(
            id=str(attempt.id),
            quiz_id=str(quiz.id),
            user_id=str(user_id),
            score=score,
            correct_count=correct_count,
            total_count=total_count,
            passed=score >= quiz.pass_score,
            results=[
                QuizAttemptResultItem(
                    question_id=item.question_id,
                    correct=item.correct,
                    correct_option_ids=list(item.correct_option_ids),
                    explanation=explanations[item.question_id],
                )
                for item in scored
            ],
        )

    async def _ensure_review_cards(self, user_id: UUID, scored: list[QuestionScore]) -> None:
        now = datetime.now(UTC)
        for item in scored:
            if item.correct:
                continue
            question_id = UUID(item.question_id)
            existing = await self._session.scalar(
                select(ReviewCard).where(
                    ReviewCard.user_id == user_id,
                    ReviewCard.question_id == question_id,
                )
            )
            if existing is None:
                self._session.add(
                    ReviewCard(
                        user_id=user_id,
                        question_id=question_id,
                        ease=2.5,
                        interval_days=0,
                        due_at=now,
                        repetitions=0,
                    )
                )
        await self._session.flush()
