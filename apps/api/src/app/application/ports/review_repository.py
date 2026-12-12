from typing import Protocol
from uuid import UUID

from app.application.dto.review import ReviewCardOut


class ReviewRepository(Protocol):
    async def list_due_reviews(self, user_id: UUID) -> list[ReviewCardOut]: ...

    async def grade_review(
        self, user_id: UUID, question_id: UUID, quality: int
    ) -> ReviewCardOut: ...
