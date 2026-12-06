from __future__ import annotations

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.content_import import (
    GlossaryMetadata,
    LessonBundle,
    ModuleMetadata,
    TrackMetadata,
)
from app.infrastructure.db.models import (
    GlossaryTerm,
    Lesson,
    LessonPrerequisite,
    LessonTranslation,
    Module,
    ModuleTranslation,
    Track,
    TrackTranslation,
)


class SqlAlchemyContentImportRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def import_lessons(self, bundles: list[LessonBundle]) -> dict[str, int]:
        tracks: dict[str, Track] = {}
        modules: dict[tuple[str, str], Module] = {}
        lessons_by_slug: dict[str, Lesson] = {}
        changed: list[tuple[Lesson, LessonBundle]] = []
        stats = {"created": 0, "updated": 0, "unchanged": 0}
        for bundle in bundles:
            track = await self._track(bundle.track, tracks)
            module = await self._module(bundle.module, track, modules)
            lesson, is_new = await self._lesson(bundle, module)
            lessons_by_slug[bundle.frontmatter.slug] = lesson
            if lesson.content_hash == bundle.content_hash:
                stats["unchanged"] += 1
                continue
            await self._store_lesson(lesson, bundle)
            stats["created" if is_new else "updated"] += 1
            changed.append((lesson, bundle))
        for lesson, bundle in changed:
            await self._prerequisites(lesson, bundle, lessons_by_slug)
        await self._glossary_terms(bundles)
        return stats

    async def _glossary_terms(self, bundles: list[LessonBundle]) -> None:
        terms: dict[tuple[str, str], GlossaryMetadata] = {}
        for bundle in bundles:
            for term in bundle.glossary_terms:
                key = (term.slug, term.locale)
                existing = terms.get(key)
                if existing is not None and existing != term:
                    raise ValueError(
                        f"Conflicting glossary definitions for {term.slug!r} ({term.locale})"
                    )
                terms[key] = term

        for term in terms.values():
            stored = await self._session.scalar(
                select(GlossaryTerm).where(
                    GlossaryTerm.slug == term.slug,
                    GlossaryTerm.locale == term.locale,
                )
            )
            if stored is None:
                self._session.add(
                    GlossaryTerm(
                        slug=term.slug,
                        locale=term.locale,
                        term=term.term,
                        short_definition=term.kid_definition,
                        long_definition=term.formal_definition,
                    )
                )
                continue
            stored.term = term.term
            stored.short_definition = term.kid_definition
            stored.long_definition = term.formal_definition

    async def _track(self, data: TrackMetadata, cache: dict[str, Track]) -> Track:
        slug = data.slug
        if slug in cache:
            return cache[slug]
        track = await self._session.scalar(select(Track).where(Track.slug == slug))
        if track is None:
            track = Track(slug=slug, title=data.title)
            self._session.add(track)
        track.title = data.title
        track.description = data.summary
        track.order_no = data.order
        track.icon = data.icon
        track.status = data.status
        track.is_published = track.status == "published"
        await self._session.flush()
        await self._track_translation(track, data)
        cache[slug] = track
        return track

    async def _track_translation(self, track: Track, data: TrackMetadata) -> None:
        translation = await self._session.scalar(
            select(TrackTranslation).where(
                TrackTranslation.track_id == track.id, TrackTranslation.locale == "uz"
            )
        )
        if translation is None:
            translation = TrackTranslation(track_id=track.id, locale="uz", title="")
            self._session.add(translation)
        translation.title = data.title
        translation.summary = data.summary

    async def _module(
        self, data: ModuleMetadata, track: Track, cache: dict[tuple[str, str], Module]
    ) -> Module:
        slug = data.slug
        key = (str(track.id), slug)
        if key in cache:
            return cache[key]
        module = await self._session.scalar(
            select(Module).where(Module.track_id == track.id, Module.slug == slug)
        )
        if module is None:
            module = Module(track_id=track.id, slug=slug, title=data.title)
            self._session.add(module)
        module.title = data.title
        module.description = data.summary
        module.order_no = data.order
        module.estimated_minutes = data.estimated_minutes
        module.level = data.level
        module.status = data.status
        module.is_published = module.status == "published"
        await self._session.flush()
        await self._module_translation(module, data)
        cache[key] = module
        return module

    async def _module_translation(self, module: Module, data: ModuleMetadata) -> None:
        translation = await self._session.scalar(
            select(ModuleTranslation).where(
                ModuleTranslation.module_id == module.id, ModuleTranslation.locale == "uz"
            )
        )
        if translation is None:
            translation = ModuleTranslation(module_id=module.id, locale="uz", title="")
            self._session.add(translation)
        translation.title = data.title
        translation.summary = data.summary

    async def _lesson(self, bundle: LessonBundle, module: Module) -> tuple[Lesson, bool]:
        data = bundle.frontmatter
        lesson = await self._session.scalar(
            select(Lesson).where(Lesson.module_id == module.id, Lesson.slug == data.slug)
        )
        if lesson is None:
            lesson = Lesson(module_id=module.id, slug=data.slug)
            self._session.add(lesson)
            await self._session.flush()
            return lesson, True
        return lesson, False

    async def _store_lesson(self, lesson: Lesson, bundle: LessonBundle) -> None:
        data = bundle.frontmatter
        has_previous_content = lesson.content_hash is not None
        lesson.order_no = data.order
        lesson.estimated_minutes = data.estimated_minutes
        lesson.content_path = bundle.content_path
        lesson.content_hash = bundle.content_hash
        lesson.scene_key = bundle.scene_key
        if has_previous_content:
            lesson.version += 1
        await self._session.flush()
        await self._lesson_translation(lesson, bundle)

    async def _lesson_translation(self, lesson: Lesson, bundle: LessonBundle) -> None:
        translation = await self._session.scalar(
            select(LessonTranslation).where(
                LessonTranslation.lesson_id == lesson.id, LessonTranslation.locale == "uz"
            )
        )
        if translation is None:
            translation = LessonTranslation(lesson_id=lesson.id, locale="uz", title="", body_mdx="")
            self._session.add(translation)
        translation.title = bundle.frontmatter.title
        translation.summary = ""
        translation.body_mdx = bundle.body_mdx

    async def _prerequisites(
        self,
        lesson: Lesson,
        bundle: LessonBundle,
        lessons_by_slug: dict[str, Lesson],
    ) -> None:
        await self._session.execute(
            delete(LessonPrerequisite).where(LessonPrerequisite.lesson_id == lesson.id)
        )
        for slug in bundle.frontmatter.prerequisites:
            required = lessons_by_slug.get(slug)
            if required is None:
                raise ValueError(f"Unknown prerequisite lesson slug: {slug}")
            self._session.add(
                LessonPrerequisite(lesson_id=lesson.id, requires_lesson_id=required.id)
            )
