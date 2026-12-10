from typing import Protocol

from sqlalchemy import and_, func, or_, select, true
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased
from sqlalchemy.orm.attributes import InstrumentedAttribute
from sqlalchemy.sql.elements import ColumnElement

from app.application.dto.catalog import (
    CursorPage,
    CursorPosition,
    LessonDetail,
    LessonSummary,
    ModuleSummary,
    TrackSummary,
)
from app.application.dto.locale import DEFAULT_LOCALE, Locale
from app.domain.exceptions.catalog import CatalogAmbiguousError, CatalogNotFoundError
from app.infrastructure.db.models import (
    Lesson,
    LessonTranslation,
    Module,
    ModuleTranslation,
    Scene,
    Track,
    TrackTranslation,
)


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

    async def list_tracks(
        self, locale: Locale, cursor: str | None, limit: int
    ) -> CursorPage[TrackSummary]:
        requested = aliased(TrackTranslation)
        fallback = aliased(TrackTranslation)
        stmt = (
            select(
                Track.slug,
                func.coalesce(requested.title, fallback.title, Track.title),
                func.coalesce(requested.summary, fallback.summary, Track.description),
                Track.order_no,
            )
            .outerjoin(
                fallback,
                and_(fallback.track_id == Track.id, fallback.locale == DEFAULT_LOCALE),
            )
            .outerjoin(
                requested,
                and_(requested.track_id == Track.id, requested.locale == locale),
            )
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
        self, track_slug: str, locale: Locale, cursor: str | None, limit: int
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

        requested = aliased(ModuleTranslation)
        fallback = aliased(ModuleTranslation)
        stmt = (
            select(
                Module.slug,
                Track.slug,
                func.coalesce(requested.title, fallback.title, Module.title),
                func.coalesce(requested.summary, fallback.summary, Module.description),
                Module.order_no,
            )
            .join(Track, Track.id == Module.track_id)
            .outerjoin(
                fallback,
                and_(fallback.module_id == Module.id, fallback.locale == DEFAULT_LOCALE),
            )
            .outerjoin(
                requested,
                and_(requested.module_id == Module.id, requested.locale == locale),
            )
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
        self,
        module_slug: str,
        locale: Locale,
        cursor: str | None,
        limit: int,
        track_slug: str | None = None,
    ) -> CursorPage[LessonSummary]:
        module_query = select(Module.id).where(
            Module.slug == module_slug,
            Module.is_published.is_(True),
            Module.deleted_at.is_(None),
        )
        if track_slug is not None:
            module_query = module_query.join(Track, Track.id == Module.track_id).where(
                Track.slug == track_slug,
                Track.is_published.is_(True),
                Track.deleted_at.is_(None),
            )
        modules = (await self._session.execute(module_query.limit(2))).all()
        if not modules:
            raise CatalogNotFoundError("module", module_slug)
        if len(modules) > 1:
            raise CatalogAmbiguousError("module", module_slug)
        module = modules[0][0]

        requested = aliased(LessonTranslation)
        fallback = aliased(LessonTranslation)
        stmt = (
            select(
                Lesson.slug,
                Module.slug,
                func.coalesce(requested.title, fallback.title),
                func.coalesce(requested.summary, fallback.summary),
                Lesson.order_no,
                Lesson.estimated_minutes,
            )
            .join(Module, Module.id == Lesson.module_id)
            .join(
                fallback,
                and_(fallback.lesson_id == Lesson.id, fallback.locale == DEFAULT_LOCALE),
            )
            .outerjoin(
                requested,
                and_(requested.lesson_id == Lesson.id, requested.locale == locale),
            )
            .where(
                Lesson.module_id == module,
                Lesson.is_published.is_(True),
                Lesson.deleted_at.is_(None),
                self._after_cursor(Lesson.order_no, Lesson.slug, cursor),
            )
            .order_by(Lesson.order_no, Lesson.slug)
            .limit(limit + 1)
        )
        rows = (await self._session.execute(stmt)).all()
        return _page([LessonSummary(*row) for row in rows], limit)

    async def get_track(self, track_slug: str, locale: Locale) -> TrackSummary:
        requested = aliased(TrackTranslation)
        fallback = aliased(TrackTranslation)
        stmt = (
            select(
                Track.slug,
                func.coalesce(requested.title, fallback.title, Track.title),
                func.coalesce(requested.summary, fallback.summary, Track.description),
                Track.order_no,
            )
            .outerjoin(
                fallback,
                and_(fallback.track_id == Track.id, fallback.locale == DEFAULT_LOCALE),
            )
            .outerjoin(
                requested,
                and_(requested.track_id == Track.id, requested.locale == locale),
            )
            .where(
                Track.slug == track_slug,
                Track.is_published.is_(True),
                Track.deleted_at.is_(None),
            )
            .limit(1)
        )
        rows = (await self._session.execute(stmt)).all()
        if not rows:
            raise CatalogNotFoundError("track", track_slug)
        return TrackSummary(*rows[0])

    async def get_module(self, track_slug: str, module_slug: str, locale: Locale) -> ModuleSummary:
        requested = aliased(ModuleTranslation)
        fallback = aliased(ModuleTranslation)
        stmt = (
            select(
                Module.slug,
                Track.slug,
                func.coalesce(requested.title, fallback.title, Module.title),
                func.coalesce(requested.summary, fallback.summary, Module.description),
                Module.order_no,
            )
            .join(Track, Track.id == Module.track_id)
            .outerjoin(
                fallback,
                and_(fallback.module_id == Module.id, fallback.locale == DEFAULT_LOCALE),
            )
            .outerjoin(
                requested,
                and_(requested.module_id == Module.id, requested.locale == locale),
            )
            .where(
                Track.slug == track_slug,
                Track.is_published.is_(True),
                Track.deleted_at.is_(None),
                Module.slug == module_slug,
                Module.is_published.is_(True),
                Module.deleted_at.is_(None),
            )
            .limit(1)
        )
        rows = (await self._session.execute(stmt)).all()
        if not rows:
            raise CatalogNotFoundError("module", module_slug)
        return ModuleSummary(*rows[0])

    async def get_lesson(
        self, track_slug: str, module_slug: str, lesson_slug: str, locale: Locale
    ) -> LessonDetail:
        requested = aliased(LessonTranslation)
        fallback = aliased(LessonTranslation)
        stmt = (
            select(
                Lesson.slug,
                Module.slug,
                func.coalesce(requested.title, fallback.title),
                func.coalesce(requested.summary, fallback.summary),
                Lesson.order_no,
                Lesson.estimated_minutes,
                func.coalesce(requested.body_mdx, fallback.body_mdx),
                Lesson.scene_key,
                Scene.config,
            )
            .join(Module, Module.id == Lesson.module_id)
            .join(Track, Track.id == Module.track_id)
            .outerjoin(Scene, and_(Scene.lesson_id == Lesson.id, Scene.order_no == 0))
            .join(
                fallback,
                and_(fallback.lesson_id == Lesson.id, fallback.locale == DEFAULT_LOCALE),
            )
            .outerjoin(
                requested,
                and_(requested.lesson_id == Lesson.id, requested.locale == locale),
            )
            .where(
                Track.slug == track_slug,
                Track.is_published.is_(True),
                Track.deleted_at.is_(None),
                Module.slug == module_slug,
                Module.is_published.is_(True),
                Module.deleted_at.is_(None),
                Lesson.slug == lesson_slug,
                Lesson.is_published.is_(True),
                Lesson.deleted_at.is_(None),
            )
            .limit(1)
        )
        rows = (await self._session.execute(stmt)).all()
        if not rows:
            raise CatalogNotFoundError("lesson", lesson_slug)
        return LessonDetail(*rows[0])
