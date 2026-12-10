from typing import Protocol
from uuid import UUID

from app.application.dto.rag import ContentChunk


class ContentIndexRepository(Protocol):
    async def replace_lesson_chunks(
        self, lesson_id: UUID, locale: str, chunks: list[ContentChunk]
    ) -> None: ...

    async def search(
        self, query_embedding: list[float], *, locale: str, limit: int = 5
    ) -> list[ContentChunk]: ...
