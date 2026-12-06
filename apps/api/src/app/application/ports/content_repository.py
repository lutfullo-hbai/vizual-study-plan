from typing import Protocol

from app.application.dto.catalog import LessonSummary, ModuleSummary, TrackSummary


class ContentRepository(Protocol):
    async def list_tracks(self) -> list[TrackSummary]: ...

    async def list_modules(self, track_slug: str) -> list[ModuleSummary]: ...

    async def list_lessons(self, module_slug: str) -> list[LessonSummary]: ...
