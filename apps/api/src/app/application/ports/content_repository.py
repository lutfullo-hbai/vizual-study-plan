from typing import Protocol

from app.application.dto.catalog import (
    CursorPage,
    LessonDetail,
    LessonSummary,
    ModuleSummary,
    TrackSummary,
)


class ContentRepository(Protocol):
    async def list_tracks(self, cursor: str | None, limit: int) -> CursorPage[TrackSummary]: ...

    async def list_modules(
        self, track_slug: str, cursor: str | None, limit: int
    ) -> CursorPage[ModuleSummary]: ...

    async def list_lessons(
        self,
        module_slug: str,
        cursor: str | None,
        limit: int,
        track_slug: str | None = None,
    ) -> CursorPage[LessonSummary]: ...

    async def get_track(self, track_slug: str) -> TrackSummary: ...

    async def get_module(self, track_slug: str, module_slug: str) -> ModuleSummary: ...

    async def get_lesson(
        self, track_slug: str, module_slug: str, lesson_slug: str
    ) -> LessonDetail: ...
