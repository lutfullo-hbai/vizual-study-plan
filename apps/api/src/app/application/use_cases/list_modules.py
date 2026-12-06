from app.application.dto.catalog import CursorPage, ModuleSummary
from app.application.ports.content_repository import ContentRepository


class ListModules:
    def __init__(self, content: ContentRepository) -> None:
        self._content = content

    async def execute(
        self, track_slug: str, cursor: str | None, limit: int
    ) -> CursorPage[ModuleSummary]:
        return await self._content.list_modules(track_slug, cursor, limit)
