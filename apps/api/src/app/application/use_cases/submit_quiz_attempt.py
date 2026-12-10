from uuid import UUID

from app.application.dto.quiz import QuizAttemptOut
from app.application.ports.quiz_repository import QuizRepository


class SubmitQuizAttempt:
    def __init__(self, quizzes: QuizRepository) -> None:
        self._quizzes = quizzes

    async def execute(
        self,
        user_id: UUID,
        quiz_id: UUID,
        answers: dict[str, str | list[str]],
    ) -> QuizAttemptOut:
        return await self._quizzes.submit_attempt(user_id, quiz_id, answers)
