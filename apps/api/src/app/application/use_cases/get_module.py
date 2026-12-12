from app.application.dto.catalog import ModuleSummary
from app.application.dto.locale import Locale
from app.application.ports.content_repository import ContentRepository


class GetModule:
    def __init__(self, content: ContentRepository) -> None:
        self._content = content

    async def execute(self, track_slug: str, module_slug: str, locale: Locale) -> ModuleSummary:
        return await self._content.get_module(track_slug, module_slug, locale)
