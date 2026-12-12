from __future__ import annotations

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.content_import import (
    CatalogTranslation,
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
    PracticeTask,
    Question,
    QuestionOption,
    Quiz,
    Scene,
    Track,
    TrackTranslation,
)


def _catalog_translations(
    title: str, summary: str, translations: list[CatalogTranslation]
) -> list[tuple[str, str, str]]:
    return [
        ("uz", title, summary),
        *((item.locale, item.title, item.summary) for item in translations),
    ]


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
                await self._lesson_translation(lesson, bundle)
                await self._scene(lesson, bundle)
                await self._quiz(lesson, bundle, recreate=False)
                await self._practice(lesson, bundle, recreate=False)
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
        for locale, title, summary in _catalog_translations(
            data.title, data.summary, data.translations
        ):
            translation = await self._session.scalar(
                select(TrackTranslation).where(
                    TrackTranslation.track_id == track.id, TrackTranslation.locale == locale
                )
            )
            if translation is None:
                translation = TrackTranslation(track_id=track.id, locale=locale, title="")
                self._session.add(translation)
            translation.title = title
            translation.summary = summary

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
        for locale, title, summary in _catalog_translations(
            data.title, data.summary, data.translations
        ):
            translation = await self._session.scalar(
                select(ModuleTranslation).where(
                    ModuleTranslation.module_id == module.id, ModuleTranslation.locale == locale
                )
            )
            if translation is None:
                translation = ModuleTranslation(module_id=module.id, locale=locale, title="")
                self._session.add(translation)
            translation.title = title
            translation.summary = summary

    async def _lesson(self, bundle: LessonBundle, module: Module) -> tuple[Lesson, bool]:
        data = bundle.frontmatter
        lesson = await self._session.scalar(
            select(Lesson).where(Lesson.module_id == module.id, Lesson.slug == data.slug)
        )
        is_new = lesson is None
        if lesson is None:
            lesson = Lesson(module_id=module.id, slug=data.slug)
            self._session.add(lesson)
        lesson.status = module.status
        lesson.is_published = module.is_published
        await self._session.flush()
        return lesson, is_new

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
        await self._scene(lesson, bundle)
        await self._quiz(lesson, bundle, recreate=True)
        await self._practice(lesson, bundle, recreate=True)

    async def _quiz(self, lesson: Lesson, bundle: LessonBundle, *, recreate: bool) -> None:
        quiz = await self._session.scalar(select(Quiz).where(Quiz.lesson_id == lesson.id))
        if quiz is None:
            quiz = Quiz(lesson_id=lesson.id)
            self._session.add(quiz)
            await self._session.flush()
        elif not recreate:
            return
        else:
            existing = await self._session.scalars(
                select(Question).where(Question.quiz_id == quiz.id)
            )
            for question in existing:
                await self._session.delete(question)
            await self._session.flush()
        for order, item in enumerate(bundle.quiz):
            question = Question(
                quiz_id=quiz.id,
                type=item.type,
                prompt=item.prompt,
                explanation=item.explanation,
                payload=item.payload,
                order_no=order,
            )
            self._session.add(question)
            await self._session.flush()
            for option_order, option in enumerate(item.options):
                self._session.add(
                    QuestionOption(
                        question_id=question.id,
                        text=option.text,
                        is_correct=option.is_correct,
                        order_no=option_order,
                    )
                )
        await self._session.flush()

    async def _scene(self, lesson: Lesson, bundle: LessonBundle) -> None:
        scene = await self._session.scalar(
            select(Scene)
            .where(Scene.lesson_id == lesson.id, Scene.order_no == 0)
            .order_by(Scene.id)
        )
        if scene is None:
            scene = Scene(lesson_id=lesson.id, order_no=0, scene_type="scene", config={})
            self._session.add(scene)
        scene.scene_type = "scene"
        scene.config = bundle.scene

    async def _lesson_translation(self, lesson: Lesson, bundle: LessonBundle) -> None:
        translations = [
            ("uz", bundle.frontmatter.title, "", bundle.body_mdx),
            *(
                (item.locale, item.title, item.summary, item.body_mdx)
                for item in bundle.translations
            ),
        ]
        for locale, title, summary, body_mdx in translations:
            translation = await self._session.scalar(
                select(LessonTranslation).where(
                    LessonTranslation.lesson_id == lesson.id,
                    LessonTranslation.locale == locale,
                )
            )
            if translation is None:
                translation = LessonTranslation(
                    lesson_id=lesson.id, locale=locale, title="", body_mdx=""
                )
                self._session.add(translation)
            translation.title = title
            translation.summary = summary
            translation.body_mdx = body_mdx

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

    async def _practice(self, lesson: Lesson, bundle: LessonBundle, *, recreate: bool) -> None:
        task = await self._session.scalar(
            select(PracticeTask).where(PracticeTask.lesson_id == lesson.id)
        )
        if task is None:
            task = PracticeTask(
                lesson_id=lesson.id,
                kind="pyodide",
                starter_code=bundle.starter_code,
                tests=[{"name": item.name, "code": item.code} for item in bundle.practice_tests],
            )
            self._session.add(task)
            await self._session.flush()
            return
        elif not recreate:
            return
        task.kind = "pyodide"
        task.starter_code = bundle.starter_code
        task.tests = [{"name": item.name, "code": item.code} for item in bundle.practice_tests]
        await self._session.flush()
