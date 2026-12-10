from app.application.dto.catalog import CursorPage, TrackSummary
from app.application.dto.locale import Locale
from app.application.ports.content_repository import ContentRepository


class ListTracks:
    def __init__(self, content: ContentRepository) -> None:
        self._content = content

    async def execute(
        self, locale: Locale, cursor: str | None, limit: int
    ) -> CursorPage[TrackSummary]:
        return await self._content.list_tracks(locale, cursor, limit)
