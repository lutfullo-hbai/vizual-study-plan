from app.application.dto.catalog import TrackSummary
from app.application.dto.locale import Locale
from app.application.ports.content_repository import ContentRepository


class GetTrack:
    def __init__(self, content: ContentRepository) -> None:
        self._content = content

    async def execute(self, track_slug: str, locale: Locale) -> TrackSummary:
        return await self._content.get_track(track_slug, locale)
