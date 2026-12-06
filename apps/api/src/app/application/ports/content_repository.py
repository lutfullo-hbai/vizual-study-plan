from typing import Protocol

from app.application.dto.catalog import CursorPage, LessonSummary, ModuleSummary, TrackSummary


class ContentRepository(Protocol):
    async def list_tracks(self, cursor: str | None, limit: int) -> CursorPage[TrackSummary]: ...

    async def list_modules(
        self, track_slug: str, cursor: str | None, limit: int
    ) -> CursorPage[ModuleSummary]: ...

    async def list_lessons(
        self, module_slug: str, cursor: str | None, limit: int
    ) -> CursorPage[LessonSummary]: ...
