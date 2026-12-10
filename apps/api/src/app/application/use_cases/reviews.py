from uuid import UUID

from app.application.dto.review import ReviewCardOut
from app.application.ports.review_repository import ReviewRepository


class ListDueReviews:
    def __init__(self, reviews: ReviewRepository) -> None:
        self._reviews = reviews

    async def execute(self, user_id: UUID) -> list[ReviewCardOut]:
        return await self._reviews.list_due_reviews(user_id)


class GradeReview:
    def __init__(self, reviews: ReviewRepository) -> None:
        self._reviews = reviews

    async def execute(self, user_id: UUID, question_id: UUID, quality: int) -> ReviewCardOut:
        return await self._reviews.grade_review(user_id, question_id, quality)
