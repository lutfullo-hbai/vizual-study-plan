from uuid import UUID

from app.application.dto.practice import PracticeCheckOut, PracticeTaskOut
from app.application.ports.practice_repository import PracticeRepository


class GetPractice:
    def __init__(self, practice: PracticeRepository) -> None:
        self._practice = practice

    async def execute(self, track_slug: str, module_slug: str, lesson_slug: str) -> PracticeTaskOut:
        return await self._practice.get_practice_for_lesson(track_slug, module_slug, lesson_slug)


class CheckPractice:
    """Validates client-computed test results (stage-1 client-side execution).

    Server-side sandbox execution replaces the client-reported results
    behind this same contract in M6-09.
    """

    def __init__(self, practice: PracticeRepository) -> None:
        self._practice = practice

    async def execute(self, task_id: UUID, results: dict[str, bool]) -> PracticeCheckOut:
        return await self._practice.check_practice(task_id, results)
