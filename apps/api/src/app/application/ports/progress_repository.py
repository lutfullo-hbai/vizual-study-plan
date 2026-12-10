from typing import Protocol
from uuid import UUID

from app.application.dto.progress import LessonProgressOut, UserProgressOut


class ProgressRepository(Protocol):
    async def get_user_progress(self, user_id: UUID) -> UserProgressOut: ...

    async def upsert_lesson_progress(
        self,
        user_id: UUID,
        track_slug: str,
        module_slug: str,
        lesson_slug: str,
        *,
        status: str | None,
        add_seconds: int,
    ) -> LessonProgressOut: ...
