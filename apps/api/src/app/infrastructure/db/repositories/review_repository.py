from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.review import ReviewCardOut
from app.application.use_cases.sm2 import ReviewState, apply_review
from app.domain.exceptions.catalog import CatalogNotFoundError
from app.infrastructure.db.models import Question, QuestionOption, ReviewCard


class SqlAlchemyReviewRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def _correct_option_texts(self, question_id: UUID) -> list[str]:
        options = await self._session.scalars(
            select(QuestionOption)
            .where(
                QuestionOption.question_id == question_id,
                QuestionOption.is_correct.is_(True),
            )
            .order_by(QuestionOption.order_no, QuestionOption.id)
        )
        return [option.text for option in options]

    async def _to_out(self, card: ReviewCard, question: Question) -> ReviewCardOut:
        return ReviewCardOut(
            id=str(card.id),
            question_id=str(question.id),
            prompt=question.prompt,
            explanation=question.explanation,
            correct_option_texts=await self._correct_option_texts(question.id),
            ease=card.ease,
            interval_days=card.interval_days,
            due_at=card.due_at,
            repetitions=card.repetitions,
        )

    async def list_due_reviews(self, user_id: UUID) -> list[ReviewCardOut]:
        now = datetime.now(UTC)
        rows = await self._session.execute(
            select(ReviewCard, Question)
            .join(Question, Question.id == ReviewCard.question_id)
            .where(
                ReviewCard.user_id == user_id,
                ReviewCard.due_at <= now,
            )
            .order_by(ReviewCard.due_at, ReviewCard.id)
        )
        return [await self._to_out(card, question) for card, question in rows.all()]

    async def grade_review(self, user_id: UUID, question_id: UUID, quality: int) -> ReviewCardOut:
        question = await self._session.get(Question, question_id)
        if question is None:
            raise CatalogNotFoundError("question", str(question_id))

        card = await self._session.scalar(
            select(ReviewCard).where(
                ReviewCard.user_id == user_id,
                ReviewCard.question_id == question_id,
            )
        )
        now = datetime.now(UTC)
        if card is None:
            card = ReviewCard(
                user_id=user_id,
                question_id=question_id,
                ease=2.5,
                interval_days=0,
                due_at=now,
                repetitions=0,
            )
            self._session.add(card)
            await self._session.flush()

        outcome = apply_review(
            ReviewState(
                ease=card.ease or 2.5,
                interval_days=card.interval_days or 0,
                repetitions=card.repetitions or 0,
            ),
            quality,
            now,
        )
        card.ease = outcome.state.ease
        card.interval_days = outcome.state.interval_days
        card.repetitions = outcome.state.repetitions
        card.due_at = outcome.due_at
        await self._session.flush()
        return await self._to_out(card, question)
