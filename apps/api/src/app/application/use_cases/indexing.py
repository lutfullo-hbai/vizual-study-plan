from uuid import UUID

from app.application.dto.rag import ContentChunk
from app.application.ports.content_index_repository import ContentIndexRepository
from app.application.ports.embedding import EmbeddingPort
from app.application.use_cases.chunking import chunk_text


class IndexLessonContent:
    """(Re)indexes one lesson translation: chunk → embed → replace rows."""

    def __init__(self, index: ContentIndexRepository, embeddings: EmbeddingPort) -> None:
        self._index = index
        self._embeddings = embeddings

    async def execute(self, lesson_id: UUID, locale: str, title: str, body: str) -> int:
        text = f"{title}\n\n{body}".strip()
        pieces = chunk_text(text)
        vectors = await self._embeddings.embed(pieces)
        chunks = [
            ContentChunk(
                lesson_id=str(lesson_id),
                locale=locale,
                chunk_index=position,
                content=piece,
                embedding=vector,
            )
            for position, (piece, vector) in enumerate(zip(pieces, vectors, strict=True))
        ]
        await self._index.replace_lesson_chunks(lesson_id, locale, chunks)
        return len(chunks)


class SearchContent:
    def __init__(self, index: ContentIndexRepository, embeddings: EmbeddingPort) -> None:
        self._index = index
        self._embeddings = embeddings

    async def execute(self, query: str, *, locale: str, limit: int = 5) -> list[ContentChunk]:
        [vector] = await self._embeddings.embed([query])
        return await self._index.search(vector, locale=locale, limit=limit)
