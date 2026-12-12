from uuid import UUID

from app.application.dto.progress import (
    AchievementOut,
    LessonProgressOut,
    StreakOut,
    UserProgressOut,
)
from app.application.ports.progress_repository import ProgressRepository


class GetUserProgress:
    def __init__(self, progress: ProgressRepository) -> None:
        self._progress = progress

    async def execute(self, user_id: UUID) -> UserProgressOut:
        return await self._progress.get_user_progress(user_id)


class UpdateLessonProgress:
    def __init__(self, progress: ProgressRepository) -> None:
        self._progress = progress

    async def execute(
        self,
        user_id: UUID,
        track_slug: str,
        module_slug: str,
        lesson_slug: str,
        *,
        status: str | None,
        add_seconds: int,
        feynman_text: str | None = None,
    ) -> LessonProgressOut:
        return await self._progress.upsert_lesson_progress(
            user_id,
            track_slug,
            module_slug,
            lesson_slug,
            status=status,
            add_seconds=add_seconds,
            feynman_text=feynman_text,
        )


class GetUserStreak:
    def __init__(self, progress: ProgressRepository) -> None:
        self._progress = progress

    async def execute(self, user_id: UUID) -> StreakOut:
        return await self._progress.get_streak(user_id)


class ListUserAchievements:
    def __init__(self, progress: ProgressRepository) -> None:
        self._progress = progress

    async def execute(self, user_id: UUID) -> list[AchievementOut]:
        return await self._progress.list_achievements(user_id)
