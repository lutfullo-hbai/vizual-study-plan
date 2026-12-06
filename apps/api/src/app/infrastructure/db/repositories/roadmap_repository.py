from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.engine import Row
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.elements import ColumnElement

from app.application.dto.roadmap import RoadmapEdge, RoadmapGraph, RoadmapNode
from app.infrastructure.db.models import (
    Lesson,
    LessonPrerequisite,
    LessonTranslation,
    Module,
    Track,
)

TrackRow = Row[UUID, str, str, int]
ModuleRow = Row[UUID, str, str, str, int, int | None]
LessonRow = Row[UUID, str, str, str, str, int, int]


class SqlAlchemyRoadmapRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @staticmethod
    def _track_id(slug: str) -> str:
        return f"track:{slug}"

    @staticmethod
    def _module_id(track_slug: str, module_slug: str) -> str:
        return f"module:{track_slug}/{module_slug}"

    @staticmethod
    def _lesson_id(track_slug: str, module_slug: str, lesson_slug: str) -> str:
        return f"lesson:{track_slug}/{module_slug}/{lesson_slug}"

    async def _tracks(self) -> Sequence[TrackRow]:
        statement = (
            select(Track.id, Track.slug, Track.title, Track.order_no)
            .where(Track.is_published.is_(True), Track.deleted_at.is_(None))
            .order_by(Track.order_no, Track.slug)
        )
        return (await self._session.execute(statement)).all()

    async def _modules(self) -> Sequence[ModuleRow]:
        statement = (
            select(
                Module.id,
                Module.slug,
                Track.slug,
                Module.title,
                Module.order_no,
                Module.estimated_minutes,
            )
            .join(Track, Track.id == Module.track_id)
            .where(
                Track.is_published.is_(True),
                Track.deleted_at.is_(None),
                Module.is_published.is_(True),
                Module.deleted_at.is_(None),
            )
            .order_by(Track.order_no, Track.slug, Module.order_no, Module.slug)
        )
        return (await self._session.execute(statement)).all()

    async def _lessons(self) -> Sequence[LessonRow]:
        statement = (
            select(
                Lesson.id,
                Lesson.slug,
                Module.slug,
                Track.slug,
                LessonTranslation.title,
                Lesson.order_no,
                Lesson.estimated_minutes,
            )
            .join(Module, Module.id == Lesson.module_id)
            .join(Track, Track.id == Module.track_id)
            .join(LessonTranslation, LessonTranslation.lesson_id == Lesson.id)
            .where(*self._lesson_filters())
            .order_by(
                Track.order_no,
                Track.slug,
                Module.order_no,
                Module.slug,
                Lesson.order_no,
                Lesson.slug,
            )
        )
        return (await self._session.execute(statement)).all()

    @staticmethod
    def _lesson_filters() -> tuple[ColumnElement[bool], ...]:
        return (
            Track.is_published.is_(True),
            Track.deleted_at.is_(None),
            Module.is_published.is_(True),
            Module.deleted_at.is_(None),
            Lesson.is_published.is_(True),
            Lesson.deleted_at.is_(None),
            LessonTranslation.locale == "uz",
        )

    def _track_nodes(self, tracks: Sequence[TrackRow]) -> list[RoadmapNode]:
        return [
            RoadmapNode(self._track_id(row[1]), "track", row[1], row[2], row[3], None)
            for row in tracks
        ]

    def _module_nodes(self, modules: Sequence[ModuleRow]) -> list[RoadmapNode]:
        return [
            RoadmapNode(self._module_id(row[2], row[1]), "module", row[1], row[3], row[4], row[5])
            for row in modules
        ]

    def _lesson_nodes(self, lessons: Sequence[LessonRow]) -> list[RoadmapNode]:
        return [
            RoadmapNode(
                self._lesson_id(row[3], row[2], row[1]),
                "lesson",
                row[1],
                row[4],
                row[5],
                row[6],
            )
            for row in lessons
        ]

    def _contains_edges(
        self, modules: Sequence[ModuleRow], lessons: Sequence[LessonRow]
    ) -> list[RoadmapEdge]:
        return [
            RoadmapEdge(self._track_id(row[2]), self._module_id(row[2], row[1]), "contains")
            for row in modules
        ] + [
            RoadmapEdge(
                self._module_id(row[3], row[2]),
                self._lesson_id(row[3], row[2], row[1]),
                "contains",
            )
            for row in lessons
        ]

    async def _prerequisite_edges(self, lessons: Sequence[LessonRow]) -> list[RoadmapEdge]:
        node_ids = {row[0]: self._lesson_id(row[3], row[2], row[1]) for row in lessons}
        if not node_ids:
            return []
        statement = (
            select(LessonPrerequisite.lesson_id, LessonPrerequisite.requires_lesson_id)
            .where(
                LessonPrerequisite.lesson_id.in_(node_ids),
                LessonPrerequisite.requires_lesson_id.in_(node_ids),
            )
            .order_by(LessonPrerequisite.lesson_id, LessonPrerequisite.requires_lesson_id)
        )
        rows = (await self._session.execute(statement)).all()
        return [RoadmapEdge(node_ids[row[1]], node_ids[row[0]], "prerequisite") for row in rows]

    async def get_graph(self) -> RoadmapGraph:
        tracks = await self._tracks()
        modules = await self._modules()
        lessons = await self._lessons()
        nodes = [
            *self._track_nodes(tracks),
            *self._module_nodes(modules),
            *self._lesson_nodes(lessons),
        ]
        edges = self._contains_edges(modules, lessons)
        edges.extend(await self._prerequisite_edges(lessons))
        return RoadmapGraph(nodes=nodes, edges=edges)
