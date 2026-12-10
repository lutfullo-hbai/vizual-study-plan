from typing import Protocol
from uuid import UUID

from app.application.dto.quiz import QuizAttemptOut, QuizDetail


class QuizRepository(Protocol):
    async def get_quiz_for_lesson(
        self, track_slug: str, module_slug: str, lesson_slug: str
    ) -> QuizDetail: ...

    async def submit_attempt(
        self,
        user_id: UUID,
        quiz_id: UUID,
        answers: dict[str, str | list[str]],
    ) -> QuizAttemptOut: ...
