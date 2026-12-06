from app.application.dto.catalog import ModuleSummary
from app.application.ports.content_repository import ContentRepository


class ListModules:
    def __init__(self, content: ContentRepository) -> None:
        self._content = content

    async def execute(self, track_slug: str) -> list[ModuleSummary]:
        return await self._content.list_modules(track_slug)
