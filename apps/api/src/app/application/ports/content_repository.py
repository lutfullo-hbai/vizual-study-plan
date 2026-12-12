from typing import Protocol

from app.application.dto.catalog import (
    CursorPage,
    LessonDetail,
    LessonSummary,
    ModuleSummary,
    TrackSummary,
)
from app.application.dto.locale import Locale


class ContentRepository(Protocol):
    async def list_tracks(
        self, locale: Locale, cursor: str | None, limit: int
    ) -> CursorPage[TrackSummary]: ...

    async def list_modules(
        self, track_slug: str, locale: Locale, cursor: str | None, limit: int
    ) -> CursorPage[ModuleSummary]: ...

    async def list_lessons(
        self,
        module_slug: str,
        locale: Locale,
        cursor: str | None,
        limit: int,
        track_slug: str | None = None,
    ) -> CursorPage[LessonSummary]: ...

    async def get_track(self, track_slug: str, locale: Locale) -> TrackSummary: ...

    async def get_module(
        self, track_slug: str, module_slug: str, locale: Locale
    ) -> ModuleSummary: ...

    async def get_lesson(
        self, track_slug: str, module_slug: str, lesson_slug: str, locale: Locale
    ) -> LessonDetail: ...
