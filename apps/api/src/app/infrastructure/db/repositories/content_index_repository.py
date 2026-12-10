from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.rag import ContentChunk
from app.infrastructure.db.rag_models import ContentEmbedding


class SqlAlchemyContentIndexRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def replace_lesson_chunks(
        self, lesson_id: UUID, locale: str, chunks: list[ContentChunk]
    ) -> None:
        await self._session.execute(
            delete(ContentEmbedding).where(
                ContentEmbedding.lesson_id == lesson_id,
                ContentEmbedding.locale == locale,
            )
        )
        for chunk in chunks:
            self._session.add(
                ContentEmbedding(
                    lesson_id=lesson_id,
                    locale=locale,
                    chunk_index=chunk.chunk_index,
                    content=chunk.content,
                    embedding=chunk.embedding,
                )
            )
        await self._session.flush()

    async def search(
        self, query_embedding: list[float], *, locale: str, limit: int = 5
    ) -> list[ContentChunk]:
        rows = await self._session.scalars(
            select(ContentEmbedding)
            .where(ContentEmbedding.locale == locale)
            .order_by(ContentEmbedding.embedding.cosine_distance(query_embedding))
            .limit(limit)
        )
        return [
            ContentChunk(
                lesson_id=str(row.lesson_id),
                locale=row.locale,
                chunk_index=row.chunk_index,
                content=row.content,
                embedding=list(row.embedding),
            )
            for row in rows
        ]
