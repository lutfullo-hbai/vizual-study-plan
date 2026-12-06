from app.application.dto.catalog import LessonSummary
from app.application.ports.content_repository import ContentRepository


class ListLessons:
    def __init__(self, content: ContentRepository) -> None:
        self._content = content

    async def execute(self, module_slug: str) -> list[LessonSummary]:
        return await self._content.list_lessons(module_slug)
