"""Index published lesson translations into content_embeddings.

Reads every LessonTranslation of a published lesson, chunks it, embeds via
the configured embedding port, and replaces that lesson+locale's chunks.
Safe to re-run: indexing is a full replace per lesson/locale.
"""

import asyncio
import json

from sqlalchemy import select

from app.application.use_cases.indexing import IndexLessonContent
from app.core.config import settings
from app.infrastructure.db.models import Lesson, LessonTranslation
from app.infrastructure.db.repositories.content_index_repository import (
    SqlAlchemyContentIndexRepository,
)
from app.infrastructure.db.session import SessionFactory
from app.infrastructure.embeddings import build_embedding_port


async def index_all_content() -> dict[str, int]:
    stats = {"lessons": 0, "chunks": 0}
    async with SessionFactory() as session:
        rows = (
            await session.execute(
                select(
                    Lesson.id,
                    LessonTranslation.locale,
                    LessonTranslation.title,
                    LessonTranslation.body_mdx,
                )
                .join(
                    LessonTranslation,
                    LessonTranslation.lesson_id == Lesson.id,
                )
                .where(
                    Lesson.is_published.is_(True),
                    Lesson.deleted_at.is_(None),
                )
                .order_by(Lesson.id, LessonTranslation.locale)
            )
        ).all()
        indexer = IndexLessonContent(
            SqlAlchemyContentIndexRepository(session),
            build_embedding_port(settings),
        )
        indexed_lessons: set[tuple[object, str]] = set()
        for lesson_id, locale, title, body in rows:
            chunks = await indexer.execute(lesson_id, locale, title, body)
            stats["chunks"] += chunks
            indexed_lessons.add((lesson_id, locale))
            await session.commit()
        stats["lessons"] = len({lesson_id for lesson_id, _ in indexed_lessons})
    return stats


def main() -> None:
    print(json.dumps(asyncio.run(index_all_content()), sort_keys=True))


if __name__ == "__main__":
    main()
