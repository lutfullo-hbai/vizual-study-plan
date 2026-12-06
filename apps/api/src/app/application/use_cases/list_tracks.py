from app.application.dto.catalog import TrackSummary
from app.application.ports.content_repository import ContentRepository


class ListTracks:
    def __init__(self, content: ContentRepository) -> None:
        self._content = content

    async def execute(self) -> list[TrackSummary]:
        return await self._content.list_tracks()
