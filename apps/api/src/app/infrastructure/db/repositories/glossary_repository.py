from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.glossary import GlossaryEntry, GlossaryPage
from app.domain.exceptions.catalog import CatalogNotFoundError
from app.infrastructure.db.models import GlossaryTerm


class SqlAlchemyGlossaryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_terms(self, locale: str, cursor: str | None, limit: int) -> GlossaryPage:
        stmt = select(
            GlossaryTerm.slug,
            GlossaryTerm.locale,
            GlossaryTerm.term,
            GlossaryTerm.short_definition,
            GlossaryTerm.long_definition,
        ).where(GlossaryTerm.locale == locale)
        if cursor is not None:
            stmt = stmt.where(GlossaryTerm.slug > cursor)
        stmt = stmt.order_by(GlossaryTerm.slug).limit(limit + 1)
        rows = (await self._session.execute(stmt)).all()
        has_next = len(rows) > limit
        items = [GlossaryEntry(*row) for row in rows[:limit]]
        next_cursor = items[-1].slug if has_next else None
        return GlossaryPage(items=items, next_cursor=next_cursor)

    async def get_term(self, slug: str, locale: str) -> GlossaryEntry:
        rows = (
            await self._session.execute(
                select(
                    GlossaryTerm.slug,
                    GlossaryTerm.locale,
                    GlossaryTerm.term,
                    GlossaryTerm.short_definition,
                    GlossaryTerm.long_definition,
                ).where(
                    GlossaryTerm.slug == slug,
                    GlossaryTerm.locale == locale,
                )
            )
        ).all()
        if not rows:
            raise CatalogNotFoundError("glossary term", slug)
        return GlossaryEntry(*rows[0])
