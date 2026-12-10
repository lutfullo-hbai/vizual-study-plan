from typing import Protocol
from uuid import UUID

from app.application.dto.practice import PracticeCheckOut, PracticeTaskOut


class PracticeRepository(Protocol):
    async def get_practice_for_lesson(
        self, track_slug: str, module_slug: str, lesson_slug: str
    ) -> PracticeTaskOut: ...

    async def check_practice(self, task_id: UUID, results: dict[str, bool]) -> PracticeCheckOut: ...
