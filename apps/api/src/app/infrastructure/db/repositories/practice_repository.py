from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.practice import (
    PracticeCheckItem,
    PracticeCheckOut,
    PracticeTaskOut,
    PracticeTestOut,
)
from app.domain.exceptions.catalog import CatalogNotFoundError
from app.infrastructure.db.models import Lesson, Module, PracticeTask, Track


class SqlAlchemyPracticeRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def _task_for_lesson(self, lesson_id: UUID) -> PracticeTask | None:
        return await self._session.scalar(
            select(PracticeTask).where(PracticeTask.lesson_id == lesson_id)
        )

    async def get_practice_for_lesson(
        self, track_slug: str, module_slug: str, lesson_slug: str
    ) -> PracticeTaskOut:
        lesson_id = await self._session.scalar(
            select(Lesson.id)
            .join(Module, Module.id == Lesson.module_id)
            .join(Track, Track.id == Module.track_id)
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
        )
        if lesson_id is None:
            raise CatalogNotFoundError("lesson", lesson_slug)
        task = await self._task_for_lesson(lesson_id)
        if task is None:
            raise CatalogNotFoundError("practice", lesson_slug)
        return self._to_out(task, lesson_slug)

    def _to_out(self, task: PracticeTask, lesson_slug: str) -> PracticeTaskOut:
        tests = [
            PracticeTestOut(name=str(item.get("name", "")), code=str(item.get("code", "")))
            for item in task.tests
            if isinstance(item, dict)
        ]
        return PracticeTaskOut(
            id=str(task.id),
            lesson_slug=lesson_slug,
            kind=task.kind,
            starter_code=task.starter_code,
            tests=tests,
        )

    async def check_practice(self, task_id: UUID, results: dict[str, bool]) -> PracticeCheckOut:
        task = await self._session.get(PracticeTask, task_id)
        if task is None:
            raise CatalogNotFoundError("practice", str(task_id))

        valid_names = {
            str(item.get("name", ""))
            for item in task.tests
            if isinstance(item, dict) and isinstance(item.get("name"), str)
        }
        unknown = sorted(set(results) - valid_names)
        if unknown:
            raise CatalogNotFoundError("practice_test", unknown[0])

        items = [
            PracticeCheckItem(name=name, passed=bool(results.get(name, False)))
            for name in sorted(valid_names)
        ]
        return PracticeCheckOut(
            task_id=str(task.id),
            passed=all(item.passed for item in items) and len(items) > 0,
            results=items,
        )
