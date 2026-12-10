from app.application.dto.catalog import CursorPage, LessonSummary
from app.application.dto.locale import Locale
from app.application.ports.content_repository import ContentRepository


class ListLessons:
    def __init__(self, content: ContentRepository) -> None:
        self._content = content

    async def execute(
        self,
        module_slug: str,
        locale: Locale,
        cursor: str | None,
        limit: int,
        track_slug: str | None = None,
    ) -> CursorPage[LessonSummary]:
        return await self._content.list_lessons(module_slug, locale, cursor, limit, track_slug)
