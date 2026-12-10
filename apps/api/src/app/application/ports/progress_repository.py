from typing import Protocol
from uuid import UUID

from app.application.dto.progress import (
    AchievementOut,
    LessonProgressOut,
    StreakOut,
    UserProgressOut,
)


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
        feynman_text: str | None = None,
    ) -> LessonProgressOut: ...

    async def get_streak(self, user_id: UUID) -> StreakOut: ...

    async def list_achievements(self, user_id: UUID) -> list[AchievementOut]: ...
