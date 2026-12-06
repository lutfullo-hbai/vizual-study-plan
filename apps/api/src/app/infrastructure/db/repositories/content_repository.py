from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.catalog import LessonSummary, ModuleSummary, TrackSummary
from app.domain.exceptions.catalog import CatalogNotFoundError
from app.infrastructure.db.models import Lesson, LessonTranslation, Module, Track


class SqlAlchemyContentRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_tracks(self) -> list[TrackSummary]:
        stmt = (
            select(Track.slug, Track.title, Track.description, Track.order_no)
            .where(Track.is_published.is_(True), Track.deleted_at.is_(None))
            .order_by(Track.order_no, Track.title)
        )
        rows = (await self._session.execute(stmt)).all()
        return [TrackSummary(*row) for row in rows]

    async def list_modules(self, track_slug: str) -> list[ModuleSummary]:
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
            )
            .order_by(Module.order_no, Module.title)
        )
        rows = (await self._session.execute(stmt)).all()
        return [ModuleSummary(*row) for row in rows]

    async def list_lessons(self, module_slug: str) -> list[LessonSummary]:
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
            )
            .order_by(Lesson.order_no, LessonTranslation.title)
        )
        rows = (await self._session.execute(stmt)).all()
        return [LessonSummary(*row) for row in rows]
