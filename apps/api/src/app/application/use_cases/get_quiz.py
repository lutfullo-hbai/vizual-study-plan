from app.application.dto.quiz import QuizDetail
from app.application.ports.quiz_repository import QuizRepository


class GetQuiz:
    def __init__(self, quizzes: QuizRepository) -> None:
        self._quizzes = quizzes

    async def execute(self, track_slug: str, module_slug: str, lesson_slug: str) -> QuizDetail:
        return await self._quizzes.get_quiz_for_lesson(track_slug, module_slug, lesson_slug)
