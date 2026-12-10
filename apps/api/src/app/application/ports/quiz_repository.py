from typing import Protocol

from app.application.dto.quiz import QuizDetail


class QuizRepository(Protocol):
    async def get_quiz_for_lesson(
        self, track_slug: str, module_slug: str, lesson_slug: str
    ) -> QuizDetail: ...
