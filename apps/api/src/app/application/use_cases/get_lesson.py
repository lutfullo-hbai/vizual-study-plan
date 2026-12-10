from app.application.dto.catalog import LessonDetail
from app.application.dto.locale import Locale
from app.application.ports.content_repository import ContentRepository


class GetLesson:
    def __init__(self, content: ContentRepository) -> None:
        self._content = content

    async def execute(
        self, track_slug: str, module_slug: str, lesson_slug: str, locale: Locale
    ) -> LessonDetail:
        return await self._content.get_lesson(track_slug, module_slug, lesson_slug, locale)
