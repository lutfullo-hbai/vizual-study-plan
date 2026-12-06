from typing import Protocol

from sqlalchemy import and_, or_, select, true
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.attributes import InstrumentedAttribute
from sqlalchemy.sql.elements import ColumnElement

from app.application.dto.catalog import (
    CursorPage,
    CursorPosition,
    LessonSummary,
    ModuleSummary,
    TrackSummary,
)
from app.domain.exceptions.catalog import CatalogNotFoundError
from app.infrastructure.db.models import Lesson, LessonTranslation, Module, Track


class _PageItem(Protocol):
    @property
    def slug(self) -> str: ...

    @property
    def order_no(self) -> int: ...


def _page[ItemT: _PageItem](items: list[ItemT], limit: int) -> CursorPage[ItemT]:
    has_next = len(items) > limit
    page_items = items[:limit]
    cursor = (
        CursorPosition(page_items[-1].order_no, page_items[-1].slug).encode() if has_next else None
    )
    return CursorPage(items=page_items, next_cursor=cursor)


class SqlAlchemyContentRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @staticmethod
    def _after_cursor(
        order_column: InstrumentedAttribute[int],
        slug_column: InstrumentedAttribute[str],
        cursor: str | None,
    ) -> ColumnElement[bool]:
        if cursor is None:
            return true()
        position = CursorPosition.parse(cursor)
        return or_(
            order_column > position.order_no,
            and_(order_column == position.order_no, slug_column > position.slug),
        )

    async def list_tracks(self, cursor: str | None, limit: int) -> CursorPage[TrackSummary]:
        stmt = (
            select(Track.slug, Track.title, Track.description, Track.order_no)
            .where(
                Track.is_published.is_(True),
                Track.deleted_at.is_(None),
                self._after_cursor(Track.order_no, Track.slug, cursor),
            )
            .order_by(Track.order_no, Track.slug)
            .limit(limit + 1)
        )
        rows = (await self._session.execute(stmt)).all()
        return _page([TrackSummary(*row) for row in rows], limit)

    async def list_modules(
        self, track_slug: str, cursor: str | None, limit: int
    ) -> CursorPage[ModuleSummary]:
        track = (
            await self._session.execute(
                select(Track.id).where(
                    Track.slug == track_slug,
                    Track.is_published.is_(True),
                    Track.deleted_at.is_(None),
                )
            )
        ).scalar_one_or_none()
        if track is None:
            raise CatalogNotFoundError("track", track_slug)

        stmt = (
            select(Module.slug, Track.slug, Module.title, Module.description, Module.order_no)
            .join(Track, Track.id == Module.track_id)
            .where(
                Module.track_id == track,
                Module.is_published.is_(True),
                Module.deleted_at.is_(None),
                self._after_cursor(Module.order_no, Module.slug, cursor),
            )
            .order_by(Module.order_no, Module.slug)
            .limit(limit + 1)
        )
        rows = (await self._session.execute(stmt)).all()
        return _page([ModuleSummary(*row) for row in rows], limit)

    async def list_lessons(
        self, module_slug: str, cursor: str | None, limit: int
    ) -> CursorPage[LessonSummary]:
        module = (
            await self._session.execute(
                select(Module.id).where(
                    Module.slug == module_slug,
                    Module.is_published.is_(True),
                    Module.deleted_at.is_(None),
                )
            )
        ).scalar_one_or_none()
        if module is None:
            raise CatalogNotFoundError("module", module_slug)

        stmt = (
            select(
                Lesson.slug,
                Module.slug,
                LessonTranslation.title,
                LessonTranslation.summary,
                Lesson.order_no,
                Lesson.estimated_minutes,
            )
            .join(Module, Module.id == Lesson.module_id)
            .join(LessonTranslation, LessonTranslation.lesson_id == Lesson.id)
            .where(
                Lesson.module_id == module,
                Lesson.is_published.is_(True),
                Lesson.deleted_at.is_(None),
                LessonTranslation.locale == "uz",
                self._after_cursor(Lesson.order_no, Lesson.slug, cursor),
            )
            .order_by(Lesson.order_no, Lesson.slug)
            .limit(limit + 1)
        )
        rows = (await self._session.execute(stmt)).all()
        return _page([LessonSummary(*row) for row in rows], limit)
