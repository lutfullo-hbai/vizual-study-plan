from collections.abc import AsyncIterator, Iterator
from pathlib import Path
from uuid import UUID

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from testcontainers.community.postgres import PostgresContainer

from app.application.dto.content_import import LessonBundle
from app.domain.exceptions.catalog import CatalogAmbiguousError
from app.infrastructure.db.base import Base
from app.infrastructure.db.models import (
    Achievement,
    GlossaryTerm,
    Lab,
    LabStep,
    LabSubmission,
    Lesson,
    LessonPrerequisite,
    LessonProgress,
    LessonTranslation,
    Module,
    ModuleTranslation,
    Question,
    QuestionOption,
    Quiz,
    QuizAttempt,
    ReviewCard,
    Streak,
    Track,
    TrackTranslation,
    TutorConversation,
    TutorMessage,
    User,
    UserAchievement,
)
from app.infrastructure.db.repositories.content_import_repository import (
    SqlAlchemyContentImportRepository,
)
from app.infrastructure.db.repositories.content_repository import SqlAlchemyContentRepository
from app.infrastructure.db.repositories.glossary_repository import SqlAlchemyGlossaryRepository
from app.infrastructure.db.repositories.import_history_repository import (
    SqlAlchemyImportHistoryRepository,
)
from app.infrastructure.db.repositories.lab_repository import SqlAlchemyLabRepository
from app.infrastructure.db.repositories.practice_repository import SqlAlchemyPracticeRepository
from app.infrastructure.db.repositories.progress_repository import SqlAlchemyProgressRepository
from app.infrastructure.db.repositories.quiz_repository import SqlAlchemyQuizRepository
from app.infrastructure.db.repositories.review_repository import SqlAlchemyReviewRepository
from app.infrastructure.db.repositories.roadmap_repository import SqlAlchemyRoadmapRepository
from app.scripts.content_source import load_content

pytestmark = pytest.mark.integration


@pytest.mark.asyncio
async def test_import_history_repository_reuses_idempotency_key(
    db_session: AsyncSession,
) -> None:
    admin = User(email="admin@example.com", display_name="Admin", role="admin", is_active=True)
    db_session.add(admin)
    await db_session.flush()
    repository = SqlAlchemyImportHistoryRepository(db_session)

    record, created = await repository.begin("a" * 40, "idempotency-123", admin.id)
    await db_session.commit()
    replay, replay_created = await repository.begin("a" * 40, "idempotency-123", admin.id)

    assert created is True
    assert replay_created is False
    assert replay.id == record.id


@pytest.mark.asyncio
async def test_import_history_repository_paginates_by_uuidv7(
    db_session: AsyncSession,
) -> None:
    admin = User(email="history-admin@example.com", display_name="Admin", role="admin")
    db_session.add(admin)
    await db_session.flush()
    repository = SqlAlchemyImportHistoryRepository(db_session)
    created = [
        await repository.begin("a" * 40, f"history-key-{index}", admin.id) for index in range(3)
    ]
    await db_session.commit()
    expected_ids = sorted((record.id for record, _ in created), reverse=True)

    first_page = await repository.list_imports(None, 2)
    next_page = await repository.list_imports(UUID(first_page.next_cursor), 2)

    assert [record.id for record in first_page.items] == expected_ids[:2]
    assert first_page.next_cursor == str(expected_ids[1])
    assert [record.id for record in next_page.items] == expected_ids[2:]
    assert next_page.next_cursor is None


@pytest.fixture(scope="session")
def postgres_url() -> Iterator[str]:
    with PostgresContainer("pgvector/pgvector:pg16") as postgres:
        yield postgres.get_connection_url(driver="asyncpg")


@pytest.fixture()
async def db_session(postgres_url: str) -> AsyncIterator[AsyncSession]:
    engine = create_async_engine(postgres_url)
    async with engine.begin() as connection:
        await connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await connection.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    try:
        async with factory() as session:
            yield session
    finally:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
        await engine.dispose()


def _write_content(
    root: Path,
    body: str = "Dars matni.",
    kid_definition: str = "Nomli quti",
) -> None:
    lesson_dir = root / "ai-basics" / "intro" / "first-lesson"
    lesson_dir.mkdir(parents=True, exist_ok=True)
    (root / "ai-basics" / "track.yaml").write_text(
        "slug: ai-basics\ntitle: AI asoslari\nsummary: Kirish\norder: 0\nstatus: published\n"
        "translations:\n"
        "  - {locale: ru, title: Osnovy AI, summary: Vvedenie}\n"
        "  - {locale: en, title: AI basics, summary: Introduction}\n",
        encoding="utf-8",
    )
    (root / "ai-basics" / "intro" / "module.yaml").write_text(
        "slug: intro\ntitle: Kirish\nsummary: Boshlanish\norder: 0\n"
        "estimatedMinutes: 8\nlevel: beginner\nstatus: published\n"
        "translations:\n"
        "  - {locale: ru, title: Vvedenie, summary: Nachalo}\n"
        "  - {locale: en, title: Introduction, summary: Getting started}\n",
        encoding="utf-8",
    )
    (lesson_dir / "lesson.mdx").write_text(
        "---\nslug: first-lesson\ntitle: Birinchi dars\ntrack: ai-basics\nmodule: intro\n"
        "order: 0\nestimatedMinutes: 8\nprerequisites: []\n"
        "analogy: {name: Quti, limit: Quti faqat bir narsani saqlaydi.}\n---\n"
        f"{body}\n",
        encoding="utf-8",
    )
    for name, contents in {
        "scene.json": '{"id":"intro-scene"}',
        "quiz.yaml": (
            "questions:\n"
            "  - type: single\n"
            "    prompt: O'zgaruvchi nimani saqlaydi?\n"
            "    explanation: Bitta qiymatni.\n"
            "    options: [{text: Bitta qiymat, correct: true}, {text: Hammasi}]\n"
            "  - type: true_false\n"
            "    prompt: O'zgaruvchi nom bilan chaqiriladi.\n"
            "    explanation: Nom orqali murojaat qilamiz.\n"
            "    options: [{text: To'g'ri, correct: true}, {text: Noto'g'ri}]\n"
            "  - type: short_text\n"
            "    prompt: Qiymat saqlaydigan nomli narsa nima?\n"
            "    explanation: O'zgaruvchi.\n"
            "    answer: O'zgaruvchi\n"
        ),
        "practice.py": "answer = 1\n",
        "glossary.yaml": (
            "terms:\n"
            "  - slug: variable\n"
            "    locale: uz\n"
            "    term: O'zgaruvchi\n"
            f"    kid_definition: {kid_definition}\n"
            "    formal_definition: Qiymat saqlovchi nomlangan joy\n"
            "  - slug: variable\n"
            "    locale: en\n"
            "    term: Variable\n"
            "    kid_definition: A named box\n"
            "    formal_definition: A named location that stores a value\n"
        ),
    }.items():
        (lesson_dir / name).write_text(contents, encoding="utf-8")
    translations = lesson_dir / "translations"
    translations.mkdir(exist_ok=True)
    (translations / "ru.mdx").write_text(
        "---\ntitle: Pervyy urok\nsummary: Vvedenie\n---\nRusskiy tekst.\n",
        encoding="utf-8",
    )
    (translations / "en.mdx").write_text(
        "---\ntitle: First lesson\nsummary: Introduction\n---\nEnglish text.\n",
        encoding="utf-8",
    )


async def _assert_catalog_translations(
    db_session: AsyncSession, bundles: list[LessonBundle]
) -> bool:
    track = await db_session.scalar(select(Track).where(Track.slug == "ai-basics"))
    module = await db_session.scalar(select(Module).where(Module.slug == "intro"))
    lesson = await db_session.scalar(select(Lesson).where(Lesson.slug == "first-lesson"))
    assert track is not None and module is not None and lesson is not None
    assert lesson.is_published is True
    track_ru = await db_session.scalar(
        select(TrackTranslation).where(
            TrackTranslation.track_id == track.id, TrackTranslation.locale == "ru"
        )
    )
    module_en = await db_session.scalar(
        select(ModuleTranslation).where(
            ModuleTranslation.module_id == module.id, ModuleTranslation.locale == "en"
        )
    )
    lesson_ru = await db_session.scalar(
        select(LessonTranslation).where(
            LessonTranslation.lesson_id == lesson.id, LessonTranslation.locale == "ru"
        )
    )
    assert track_ru is not None and track_ru.title == "Osnovy AI"
    assert module_en is not None and module_en.title == "Introduction"
    assert lesson_ru is not None
    assert lesson_ru.title == "Pervyy urok"
    assert lesson_ru.body_mdx == "Russkiy tekst.\n"

    repository = SqlAlchemyContentRepository(db_session)
    assert (await repository.get_track("ai-basics", "ru")).title == "Osnovy AI"
    assert (await repository.get_track("ai-basics", "uz")).title == "AI asoslari"
    assert (await repository.get_module("ai-basics", "intro", "en")).title == "Introduction"
    ru_tracks = await repository.list_tracks("ru", None, 10)
    assert [item.title for item in ru_tracks.items] == ["Osnovy AI"]
    en_modules = await repository.list_modules("ai-basics", "en", None, 10)
    assert [item.title for item in en_modules.items] == ["Introduction"]
    ru_lessons = await repository.list_lessons("intro", "ru", None, 10, "ai-basics")
    assert [item.title for item in ru_lessons.items] == ["Pervyy urok"]
    lesson_detail = await repository.get_lesson("ai-basics", "intro", "first-lesson", "ru")
    assert lesson_detail.title == "Pervyy urok"
    assert lesson_detail.body_mdx == "Russkiy tekst.\n"

    roadmap = await SqlAlchemyRoadmapRepository(db_session).get_graph("ru")
    assert next(node.title for node in roadmap.nodes if node.type == "track") == "Osnovy AI"
    assert next(node.title for node in roadmap.nodes if node.type == "module") == "Vvedenie"
    assert next(node.title for node in roadmap.nodes if node.type == "lesson") == "Pervyy urok"

    en_track = await db_session.scalar(
        select(TrackTranslation).where(
            TrackTranslation.track_id == track.id, TrackTranslation.locale == "en"
        )
    )
    en_lesson = await db_session.scalar(
        select(LessonTranslation).where(
            LessonTranslation.lesson_id == lesson.id, LessonTranslation.locale == "en"
        )
    )
    assert en_track is not None and en_lesson is not None
    await db_session.delete(en_track)
    await db_session.delete(en_lesson)
    await db_session.flush()
    assert (await repository.get_track("ai-basics", "en")).title == "AI asoslari"
    assert (await repository.get_lesson("ai-basics", "intro", "first-lesson", "en")).body_mdx == (
        "Dars matni.\n"
    )
    fallback_tracks = await repository.list_tracks("en", None, 10)
    assert [item.title for item in fallback_tracks.items] == ["AI asoslari"]
    fallback_lessons = await repository.list_lessons("intro", "en", None, 10, "ai-basics")
    assert [item.title for item in fallback_lessons.items] == ["Birinchi dars"]
    await SqlAlchemyContentImportRepository(db_session).import_lessons(bundles)
    return True


@pytest.mark.asyncio
async def test_import_is_idempotent_and_updates_changed_content(
    db_session: AsyncSession, tmp_path: Path
) -> None:
    _write_content(tmp_path)
    first = load_content(tmp_path)
    repository = SqlAlchemyContentImportRepository(db_session)

    assert await repository.import_lessons(first) == dict(created=1, updated=0, unchanged=0)
    await db_session.commit()
    stored_term = await db_session.scalar(select(GlossaryTerm).where(GlossaryTerm.locale == "uz"))
    assert stored_term is not None
    assert stored_term.slug == "variable"
    assert stored_term.short_definition == "Nomli quti"
    assert stored_term.long_definition == "Qiymat saqlovchi nomlangan joy"
    assert await _assert_catalog_translations(db_session, first)
    assert await repository.import_lessons(first) == dict(created=0, updated=0, unchanged=1)
    _write_content(
        tmp_path,
        body="Yangilangan dars matni.",
        kid_definition="Nom yozilgan quti",
    )
    changed = load_content(tmp_path)
    assert await repository.import_lessons(changed) == dict(created=0, updated=1, unchanged=0)
    await db_session.commit()
    lesson = await db_session.scalar(select(Lesson))
    assert lesson is not None
    assert lesson.version == 2
    translation = await db_session.scalar(
        select(LessonTranslation).where(LessonTranslation.locale == "uz")
    )
    assert translation is not None
    assert translation.body_mdx == "Yangilangan dars matni.\n"
    stored_term = await db_session.scalar(select(GlossaryTerm).where(GlossaryTerm.locale == "uz"))
    assert stored_term is not None
    assert stored_term.short_definition == "Nom yozilgan quti"
    glossary = SqlAlchemyGlossaryRepository(db_session)
    page = await glossary.list_terms("uz", None, 1)
    assert [term.slug for term in page.items] == ["variable"]
    assert page.next_cursor is None
    assert (await glossary.get_term("variable", "uz")).kid_definition == "Nom yozilgan quti"
    english_page = await glossary.list_terms("en", None, 1)
    assert [term.locale for term in english_page.items] == ["en"]


@pytest.mark.asyncio
async def test_catalog_lists_use_stable_cursors_for_published_content(
    db_session: AsyncSession,
) -> None:
    tracks = [
        Track(
            slug=slug,
            title=slug,
            order_no=1,
            is_published=True,
            status="published",
        )
        for slug in ("catalog-a", "catalog-b")
    ]
    db_session.add_all(tracks)
    await db_session.flush()
    modules = [
        Module(
            track_id=tracks[0].id,
            slug=slug,
            title=slug,
            order_no=1,
            is_published=True,
            status="published",
        )
        for slug in ("intro", "review")
    ]
    db_session.add_all(modules)
    db_session.add(
        Module(
            track_id=tracks[1].id,
            slug="intro",
            title="Another introduction",
            order_no=1,
            is_published=True,
            status="published",
        )
    )
    await db_session.flush()
    lessons = [
        Lesson(
            module_id=modules[0].id,
            slug=slug,
            order_no=1,
            estimated_minutes=8,
            is_published=True,
            status="published",
        )
        for slug in ("first-lesson", "second-lesson")
    ]
    db_session.add_all(lessons)
    await db_session.flush()
    db_session.add_all(
        [
            LessonTranslation(
                lesson_id=lesson.id,
                locale="uz",
                title=lesson.slug,
                summary="",
                body_mdx="",
            )
            for lesson in lessons
        ]
    )
    db_session.add(
        LessonPrerequisite(
            lesson_id=lessons[1].id,
            requires_lesson_id=lessons[0].id,
        )
    )
    repository = SqlAlchemyContentRepository(db_session)

    track_page = await repository.list_tracks("uz", None, 1)
    module_page = await repository.list_modules("catalog-a", "uz", None, 1)
    lesson_page = await repository.list_lessons("intro", "uz", None, 1, track_slug="catalog-a")
    track_detail = await repository.get_track("catalog-a", "uz")
    module_detail = await repository.get_module("catalog-a", "intro", "uz")
    lesson_detail = await repository.get_lesson("catalog-a", "intro", "first-lesson", "uz")
    roadmap = await SqlAlchemyRoadmapRepository(db_session).get_graph("uz")
    next_track_page = await repository.list_tracks("uz", track_page.next_cursor, 1)
    next_module_page = await repository.list_modules("catalog-a", "uz", module_page.next_cursor, 1)
    next_lesson_page = await repository.list_lessons(
        "intro", "uz", lesson_page.next_cursor, 1, track_slug="catalog-a"
    )

    assert [item.slug for item in track_page.items] == ["catalog-a"]
    assert track_page.next_cursor == "1:catalog-a"
    assert [item.slug for item in next_track_page.items] == ["catalog-b"]
    assert [item.slug for item in module_page.items] == ["intro"]
    assert module_page.next_cursor == "1:intro"
    assert [item.slug for item in next_module_page.items] == ["review"]
    assert [item.slug for item in lesson_page.items] == ["first-lesson"]
    assert lesson_page.next_cursor == "1:first-lesson"
    assert [item.slug for item in next_lesson_page.items] == ["second-lesson"]
    assert track_detail.slug == "catalog-a"
    assert module_detail.track_slug == "catalog-a"
    assert lesson_detail.body_mdx == ""
    assert len(roadmap.nodes) == 7
    assert len(roadmap.edges) == 6
    assert roadmap.edges[-1].source == "lesson:catalog-a/intro/first-lesson"
    assert roadmap.edges[-1].target == "lesson:catalog-a/intro/second-lesson"
    assert roadmap.edges[-1].type == "prerequisite"
    with pytest.raises(CatalogAmbiguousError):
        await repository.list_lessons("intro", "uz", None, 1)


@pytest.mark.asyncio
async def test_sample_phase0_content_is_importable_and_readable(
    db_session: AsyncSession,
) -> None:
    root = Path(__file__).resolve().parents[4] / "content"
    bundles = load_content(root)
    repository = SqlAlchemyContentImportRepository(db_session)

    result = await repository.import_lessons(bundles)
    assert result == dict(created=len(bundles), updated=0, unchanged=0)
    await db_session.commit()

    lesson = await db_session.scalar(select(Lesson).where(Lesson.slug == "ozgaruvchi-nima"))
    assert lesson is not None and lesson.is_published is True

    content = SqlAlchemyContentRepository(db_session)
    uz_tracks = (await content.list_tracks("uz", None, 50)).items
    assert uz_tracks[0].slug == "ai-basics"
    assert {item.slug for item in uz_tracks} == {bundle.frontmatter.track for bundle in bundles}
    en_titles = {
        item.slug: item.title for item in (await content.list_tracks("en", None, 50)).items
    }
    assert en_titles["ai-basics"] == "AI basics"
    ru_titles = {
        item.slug: item.title for item in (await content.list_tracks("ru", None, 50)).items
    }
    assert ru_titles["ai-basics"] == "Основы AI"
    lesson_detail = await content.get_lesson(
        "ai-basics", "dasturlash-asoslari", "ozgaruvchi-nima", "ru"
    )
    assert lesson_detail.title == "Что такое переменная?"
    assert "Как вы думаете" in lesson_detail.body_mdx
    assert lesson_detail.scene is not None
    assert lesson_detail.scene["id"] == "variable-scene"

    quiz = await SqlAlchemyQuizRepository(db_session).get_quiz_for_lesson(
        "ai-basics", "dasturlash-asoslari", "ozgaruvchi-nima"
    )
    assert len(quiz.questions) == 3
    assert [option.text for option in quiz.questions[0].options] == [
        "Bitta qiymat",
        "Butun dastur",
    ]
    assert not hasattr(quiz.questions[0].options[0], "is_correct")

    practice_repository = SqlAlchemyPracticeRepository(db_session)
    practice = await practice_repository.get_practice_for_lesson(
        "ai-basics", "dasturlash-asoslari", "ozgaruvchi-nima"
    )
    assert "yosh = 12" in practice.starter_code
    assert [item.name for item in practice.tests] == ["yosh 12 ga teng"]

    checked = await practice_repository.check_practice(UUID(practice.id), {"yosh 12 ga teng": True})
    assert checked.passed is True
    assert checked.results[0].passed is True

    roadmap = await SqlAlchemyRoadmapRepository(db_session).get_graph("en")
    assert next(node.title for node in roadmap.nodes if node.type == "lesson") == (
        "What is a variable?"
    )


@pytest.mark.asyncio
async def test_learning_schema_quiz_progress_and_cascades(db_session: AsyncSession) -> None:
    user = User(email="learner@example.com", display_name="Learner", role="learner")
    track = Track(slug="ai-basics", title="AI asoslari", order_no=0, status="published")
    db_session.add_all([user, track])
    await db_session.flush()
    module = Module(
        track_id=track.id,
        slug="intro",
        title="Kirish",
        order_no=0,
        status="published",
    )
    db_session.add(module)
    await db_session.flush()
    lesson = Lesson(
        module_id=module.id,
        slug="first-lesson",
        order_no=0,
        estimated_minutes=8,
        status="published",
    )
    db_session.add(lesson)
    await db_session.flush()

    quiz = Quiz(lesson_id=lesson.id)
    db_session.add(quiz)
    await db_session.flush()
    question = Question(
        quiz_id=quiz.id,
        type="single",
        prompt="O'zgaruvchi nimani saqlaydi?",
        explanation="Bitta qiymatni.",
        order_no=0,
    )
    db_session.add(question)
    await db_session.flush()
    db_session.add_all(
        [
            QuestionOption(
                question_id=question.id, text="Bitta qiymat", is_correct=True, order_no=0
            ),
            QuestionOption(question_id=question.id, text="Hammasi", is_correct=False, order_no=1),
        ]
    )
    attempt = QuizAttempt(
        user_id=user.id,
        quiz_id=quiz.id,
        score=80,
        answers={str(question.id): 0},
    )
    progress = LessonProgress(user_id=user.id, lesson_id=lesson.id)
    db_session.add_all([attempt, progress])
    await db_session.commit()

    assert quiz.pass_score == 70
    assert await db_session.scalar(
        select(QuestionOption).where(QuestionOption.is_correct.is_(True))
    )
    assert progress.status == "not_started"
    assert progress.time_spent_s == 0
    user_id, lesson_id, quiz_id = user.id, lesson.id, quiz.id

    db_session.add(QuizAttempt(user_id=user_id, quiz_id=quiz_id, score=101, answers={}))
    with pytest.raises(IntegrityError):
        await db_session.flush()
    await db_session.rollback()

    db_session.add(LessonProgress(user_id=user_id, lesson_id=lesson_id))
    with pytest.raises(IntegrityError):
        await db_session.flush()
    await db_session.rollback()

    stored_quiz = await db_session.get(Quiz, quiz_id)
    assert stored_quiz is not None
    await db_session.delete(stored_quiz)
    await db_session.flush()
    assert await db_session.scalar(select(Question)) is None
    assert await db_session.scalar(select(QuizAttempt)) is None


@pytest.mark.asyncio
async def test_quiz_attempt_scoring_and_persistence(
    db_session: AsyncSession, tmp_path: Path
) -> None:
    _write_content(tmp_path)
    await SqlAlchemyContentImportRepository(db_session).import_lessons(load_content(tmp_path))
    user = User(email="quizzer@example.com", display_name="Quizzer", role="learner")
    db_session.add(user)
    await db_session.commit()

    repository = SqlAlchemyQuizRepository(db_session)
    quiz = await repository.get_quiz_for_lesson("ai-basics", "intro", "first-lesson")
    questions = list(
        (
            await db_session.scalars(
                select(Question)
                .where(Question.quiz_id == UUID(quiz.id))
                .order_by(Question.order_no)
            )
        ).all()
    )
    correct_ids: dict[str, str] = {}
    for question in questions[:2]:
        option = await db_session.scalar(
            select(QuestionOption).where(
                QuestionOption.question_id == question.id,
                QuestionOption.is_correct.is_(True),
            )
        )
        assert option is not None
        correct_ids[str(question.id)] = str(option.id)

    result = await repository.submit_attempt(
        user.id,
        UUID(quiz.id),
        {**correct_ids, str(questions[2].id): "o'zgaruvchi"},
    )
    await db_session.commit()

    assert result.score == 100
    assert result.passed is True
    assert result.correct_count == 3
    assert all(item.explanation for item in result.results)

    stored = await db_session.scalar(select(QuizAttempt).where(QuizAttempt.user_id == user.id))
    assert stored is not None
    assert stored.score == 100

    earned_quiz_pass = await db_session.scalar(
        select(UserAchievement)
        .join(Achievement, Achievement.id == UserAchievement.achievement_id)
        .where(Achievement.code == "quiz-pass")
    )
    assert earned_quiz_pass is not None

    wrong_option = await db_session.scalar(
        select(QuestionOption).where(
            QuestionOption.question_id == questions[0].id,
            QuestionOption.is_correct.is_(False),
        )
    )
    assert wrong_option is not None
    await repository.submit_attempt(
        user.id, UUID(quiz.id), {str(questions[0].id): str(wrong_option.id)}
    )
    await db_session.commit()
    due = await SqlAlchemyReviewRepository(db_session).list_due_reviews(user.id)
    assert str(questions[0].id) in {card.question_id for card in due}


@pytest.mark.asyncio
async def test_progress_upsert_and_summary(db_session: AsyncSession, tmp_path: Path) -> None:
    _write_content(tmp_path)
    await SqlAlchemyContentImportRepository(db_session).import_lessons(load_content(tmp_path))
    user = User(email="progress@example.com", display_name="Progress", role="learner")
    db_session.add(user)
    await db_session.commit()

    repository = SqlAlchemyProgressRepository(db_session)
    started = await repository.upsert_lesson_progress(
        user.id,
        "ai-basics",
        "intro",
        "first-lesson",
        status="in_progress",
        add_seconds=240,
    )
    await db_session.commit()
    assert started.status == "in_progress"
    assert started.started_at is not None
    assert started.time_spent_s == 240

    completed = await repository.upsert_lesson_progress(
        user.id,
        "ai-basics",
        "intro",
        "first-lesson",
        status="completed",
        add_seconds=60,
    )
    await db_session.commit()
    assert completed.status == "completed"
    assert completed.completed_at is not None
    assert completed.time_spent_s == 300

    summary = await repository.get_user_progress(user.id)
    assert summary.completed_count == 1
    assert summary.total_count == 1
    assert summary.percent == 100
    assert summary.lessons[0].status == "completed"

    reflected = await repository.upsert_lesson_progress(
        user.id,
        "ai-basics",
        "intro",
        "first-lesson",
        status=None,
        add_seconds=0,
        feynman_text="O‘zgaruvchi — qiymat saqlaydigan nomli quti.",
    )
    await db_session.commit()
    assert reflected.feynman_text == "O‘zgaruvchi — qiymat saqlaydigan nomli quti."
    summary = await repository.get_user_progress(user.id)
    assert summary.lessons[0].feynman_text == reflected.feynman_text


@pytest.mark.asyncio
async def test_streaks_and_achievements_schema(db_session: AsyncSession) -> None:
    user = User(email="streaks@example.com", display_name="Streaks", role="learner")
    achievement = Achievement(
        code="first-lesson",
        title="Birinchi dars",
        condition={"type": "lesson_completed", "count": 1},
    )
    db_session.add_all([user, achievement])
    await db_session.commit()

    earned = UserAchievement(user_id=user.id, achievement_id=achievement.id)
    streak = Streak(user_id=user.id, current=3, longest=5)
    db_session.add_all([earned, streak])
    await db_session.commit()
    assert earned.earned_at is not None
    assert streak.last_active_date is None
    user_id, achievement_id = user.id, achievement.id

    db_session.add(UserAchievement(user_id=user_id, achievement_id=achievement_id))
    with pytest.raises(IntegrityError):
        await db_session.flush()
    await db_session.rollback()

    other = User(email="streaks2@example.com", display_name="Other", role="learner")
    db_session.add(other)
    await db_session.flush()
    broken = Streak(user_id=other.id, current=9, longest=5)
    db_session.add(broken)
    with pytest.raises(IntegrityError):
        await db_session.flush()
    await db_session.rollback()


@pytest.mark.asyncio
async def test_streak_recording_and_achievements(db_session: AsyncSession, tmp_path: Path) -> None:
    from datetime import date, timedelta

    _write_content(tmp_path)
    await SqlAlchemyContentImportRepository(db_session).import_lessons(load_content(tmp_path))
    user = User(email="streak-user@example.com", display_name="Streak User", role="learner")
    db_session.add(user)
    await db_session.commit()
    user_id = user.id

    repository = SqlAlchemyProgressRepository(db_session)
    await repository.upsert_lesson_progress(
        user_id,
        "ai-basics",
        "intro",
        "first-lesson",
        status="completed",
        add_seconds=120,
    )
    await db_session.commit()

    streak = await repository.get_streak(user_id)
    assert streak.current == 1
    assert streak.longest == 1
    assert streak.last_active_date == date.today()

    achievements = await repository.list_achievements(user_id)
    earned = {item.code: item.earned_at for item in achievements}
    assert earned["first-lesson"] is not None
    assert earned["lessons-5"] is None

    stored = await db_session.get(Streak, user_id)
    assert stored is not None
    stored.last_active_date = date.today() - timedelta(days=1)
    await db_session.commit()

    await repository.upsert_lesson_progress(
        user_id,
        "ai-basics",
        "intro",
        "first-lesson",
        status=None,
        add_seconds=10,
    )
    await db_session.commit()
    assert (await repository.get_streak(user_id)).current == 2

    stored = await db_session.get(Streak, user_id)
    assert stored is not None
    stored.last_active_date = date.today() - timedelta(days=3)
    await db_session.commit()
    await repository.upsert_lesson_progress(
        user_id,
        "ai-basics",
        "intro",
        "first-lesson",
        status=None,
        add_seconds=10,
    )
    await db_session.commit()
    reset = await repository.get_streak(user_id)
    assert reset.current == 1
    assert reset.longest == 2
    assert reset.last_active_date == date.today()


@pytest.mark.asyncio
async def test_review_due_and_grading(db_session: AsyncSession, tmp_path: Path) -> None:
    _write_content(tmp_path)
    await SqlAlchemyContentImportRepository(db_session).import_lessons(load_content(tmp_path))
    user = User(email="reviewer@example.com", display_name="Reviewer", role="learner")
    db_session.add(user)
    await db_session.commit()

    repository = SqlAlchemyReviewRepository(db_session)
    quizzes = SqlAlchemyQuizRepository(db_session)
    quiz = await quizzes.get_quiz_for_lesson("ai-basics", "intro", "first-lesson")
    question_id = UUID(quiz.questions[0].id)

    graded = await repository.grade_review(user.id, question_id, 5)
    await db_session.commit()
    assert graded.repetitions == 1
    assert graded.interval_days == 1
    assert graded.correct_option_texts == ["Bitta qiymat"]

    assert await repository.list_due_reviews(user.id) == []

    again = await repository.grade_review(user.id, question_id, 0)
    await db_session.commit()
    assert again.repetitions == 0
    assert await repository.list_due_reviews(user.id) == []

    stored = await db_session.scalar(
        select(ReviewCard).where(ReviewCard.question_id == question_id)
    )
    assert stored is not None
    from datetime import UTC, datetime, timedelta

    stored.due_at = datetime.now(UTC) - timedelta(days=1)
    await db_session.commit()
    due = await repository.list_due_reviews(user.id)
    assert [card.question_id for card in due] == [str(question_id)]


@pytest.mark.asyncio
async def test_labs_schema_constraints_and_cascades(db_session: AsyncSession) -> None:
    user = User(email="lab@example.com", display_name="Lab User", role="learner")
    track = Track(slug="labs-track", title="Labs", order_no=0, status="published")
    db_session.add_all([user, track])
    await db_session.flush()
    module = Module(track_id=track.id, slug="intro", title="Kirish", order_no=0, status="published")
    db_session.add(module)
    await db_session.flush()
    module_id = module.id

    lab = Lab(
        module_id=module.id,
        slug="git-basics",
        title="Git asoslari",
        difficulty="beginner",
        runner_kind="terminal",
    )
    db_session.add(lab)
    await db_session.flush()
    step = LabStep(
        lab_id=lab.id,
        order_no=0,
        instruction="Holatni ko'rsating",
        checker={"type": "terminal_commands", "commands": ["git status"]},
    )
    db_session.add(step)
    await db_session.flush()
    submission = LabSubmission(
        user_id=user.id,
        lab_id=lab.id,
        step_id=step.id,
        status="passed",
        result={"tests": [{"name": "status", "passed": True}]},
        duration_ms=1200,
    )
    db_session.add(submission)
    await db_session.commit()
    assert submission.status == "passed"
    lab_id = lab.id

    duplicate = Lab(
        module_id=module_id,
        slug="git-basics",
        title="Takroriy",
        difficulty="beginner",
        runner_kind="pyodide",
    )
    db_session.add(duplicate)
    with pytest.raises(IntegrityError):
        await db_session.flush()
    await db_session.rollback()

    bad_difficulty = Lab(
        module_id=module_id,
        slug="other-lab",
        title="Boshqa",
        difficulty="extreme",
        runner_kind="pyodide",
    )
    db_session.add(bad_difficulty)
    with pytest.raises(IntegrityError):
        await db_session.flush()
    await db_session.rollback()

    stored_lab = await db_session.get(Lab, lab_id)
    assert stored_lab is not None
    await db_session.delete(stored_lab)
    await db_session.flush()
    assert await db_session.scalar(select(LabStep)) is None
    assert await db_session.scalar(select(LabSubmission)) is None


@pytest.mark.asyncio
async def test_labs_repository_flow(db_session: AsyncSession) -> None:
    from app.domain.exceptions.catalog import CatalogNotFoundError

    user = User(email="lab-flow@example.com", display_name="Lab Flow", role="learner")
    track = Track(
        slug="labs-api", title="Labs API", order_no=0, status="published", is_published=True
    )
    db_session.add_all([user, track])
    await db_session.flush()
    module = Module(
        track_id=track.id,
        slug="intro",
        title="Kirish",
        order_no=0,
        status="published",
        is_published=True,
    )
    db_session.add(module)
    await db_session.flush()
    lab = Lab(
        module_id=module.id,
        slug="py-basics",
        title="Python asoslari",
        difficulty="beginner",
        runner_kind="pyodide",
    )
    db_session.add(lab)
    await db_session.flush()
    step = LabStep(
        lab_id=lab.id,
        order_no=0,
        instruction="yosh ni 12 qiling",
        checker={"tests": [{"name": "yosh", "code": "assert yosh == 12"}]},
    )
    db_session.add(step)
    await db_session.commit()
    user_id, lab_id, step_id = user.id, lab.id, step.id

    repository = SqlAlchemyLabRepository(db_session)
    summaries = await repository.list_labs("labs-api", "intro")
    assert [(item.slug, item.step_count) for item in summaries] == [("py-basics", 1)]

    detail = await repository.get_lab("labs-api", "intro", "py-basics")
    assert detail.steps[0].instruction == "yosh ni 12 qiling"
    assert detail.steps[0].checker["tests"][0]["name"] == "yosh"

    passed = await repository.submit_step_check(user_id, lab_id, step_id, {"yosh": True}, 800)
    await db_session.commit()
    assert passed.passed is True
    assert passed.status == "passed"

    failed = await repository.submit_step_check(user_id, lab_id, step_id, {"yosh": False}, None)
    await db_session.commit()
    assert failed.passed is False
    assert failed.status == "failed"

    with pytest.raises(CatalogNotFoundError):
        await repository.submit_step_check(user_id, lab_id, step_id, {"unknown": True}, None)


@pytest.mark.asyncio
async def test_import_labs_is_idempotent_and_preserves_steps(
    db_session: AsyncSession, tmp_path: Path
) -> None:
    from app.scripts.import_labs import import_labs, load_labs

    _write_content(tmp_path)
    await SqlAlchemyContentImportRepository(db_session).import_lessons(load_content(tmp_path))
    lab_dir = tmp_path / "labs" / "py-lab"
    lab_dir.mkdir(parents=True)
    (lab_dir / "lab.yaml").write_text(
        "slug: py-lab\n"
        "title: Python lab\n"
        "module: {track: ai-basics, module: intro}\n"
        "difficulty: beginner\n"
        "runner_kind: pyodide\n"
        "steps:\n"
        "  - instruction: yosh yozing\n"
        "    checker:\n"
        "      starter_code: '# yosh = '\n"
        "      tests: [{name: yosh, code: 'assert yosh == 12'}]\n",
        encoding="utf-8",
    )

    labs_root = tmp_path / "labs"
    assert await import_labs(load_labs(labs_root), db_session) == {"created": 1, "updated": 0}
    await db_session.commit()

    repository = SqlAlchemyLabRepository(db_session)
    detail = await repository.get_lab("ai-basics", "intro", "py-lab")
    assert detail.steps[0].instruction == "yosh yozing"
    step_id = UUID(detail.steps[0].id)
    lab_id = UUID(detail.id)

    user = User(email="lab-import@example.com", display_name="Lab", role="learner")
    db_session.add(user)
    await db_session.flush()
    db_session.add(
        LabSubmission(
            user_id=user.id,
            lab_id=lab_id,
            step_id=step_id,
            status="passed",
            result={},
        )
    )
    await db_session.commit()

    (lab_dir / "lab.yaml").write_text(
        (lab_dir / "lab.yaml")
        .read_text(encoding="utf-8")
        .replace("yosh yozing", "yoshni 12 qiling"),
        encoding="utf-8",
    )
    assert await import_labs(load_labs(labs_root), db_session) == {
        "created": 0,
        "updated": 1,
    }
    await db_session.commit()

    reloaded = await repository.get_lab("ai-basics", "intro", "py-lab")
    assert reloaded.steps[0].id == detail.steps[0].id
    assert reloaded.steps[0].instruction == "yoshni 12 qiling"
    assert await db_session.scalar(select(LabSubmission)) is not None


@pytest.mark.asyncio
async def test_rag_index_and_search(db_session: AsyncSession) -> None:
    from app.application.use_cases.indexing import IndexLessonContent, SearchContent
    from app.infrastructure.db.repositories.content_index_repository import (
        SqlAlchemyContentIndexRepository,
    )
    from app.infrastructure.embeddings import FakeEmbeddings

    track = Track(slug="rag-track", title="RAG", order_no=0, status="published", is_published=True)
    db_session.add(track)
    await db_session.flush()
    module = Module(
        track_id=track.id,
        slug="intro",
        title="Kirish",
        order_no=0,
        status="published",
        is_published=True,
    )
    db_session.add(module)
    await db_session.flush()
    variable_lesson = Lesson(
        module_id=module.id,
        slug="variables",
        order_no=0,
        estimated_minutes=8,
        status="published",
        is_published=True,
    )
    cooking_lesson = Lesson(
        module_id=module.id,
        slug="cooking",
        order_no=1,
        estimated_minutes=8,
        status="published",
        is_published=True,
    )
    db_session.add_all([variable_lesson, cooking_lesson])
    await db_session.flush()

    embeddings = FakeEmbeddings()
    index_repository = SqlAlchemyContentIndexRepository(db_session)
    indexer = IndexLessonContent(index_repository, embeddings)
    variable_id, cooking_id = variable_lesson.id, cooking_lesson.id
    assert (
        await indexer.execute(
            variable_id,
            "uz",
            "O'zgaruvchi",
            "O'zgaruvchi qiymat saqlaydigan nomli quti. Qiymat nom orqali o'qiladi.",
        )
        >= 1
    )
    await indexer.execute(
        cooking_id,
        "uz",
        "Pishiriq",
        "Non pishirish uchun un, suv va tuz aralashtiriladi. Xamir oshiriladi.",
    )
    await db_session.commit()

    results = await SearchContent(index_repository, embeddings).execute(
        "o'zgaruvchi qiymat saqlaydi", locale="uz", limit=2
    )
    assert results
    assert results[0].lesson_id == str(variable_id)
    assert "O'zgaruvchi" in results[0].content


@pytest.mark.asyncio
async def test_tutor_schema_messages_and_cascades(db_session: AsyncSession) -> None:
    user = User(email="tutor-schema@example.com", display_name="Tutor", role="learner")
    db_session.add(user)
    await db_session.flush()
    conversation = TutorConversation(user_id=user.id)
    db_session.add(conversation)
    await db_session.flush()
    conversation_id = conversation.id
    db_session.add_all(
        [
            TutorMessage(
                conversation_id=conversation_id, role="user", content="Salom", tokens_used=3
            ),
            TutorMessage(
                conversation_id=conversation_id,
                role="assistant",
                content="Salom! Savolingiz qanday?",
                tokens_used=42,
                prompt_version="v1.0.0",
            ),
        ]
    )
    await db_session.commit()

    bad = TutorMessage(conversation_id=conversation_id, role="tool", content="x")
    db_session.add(bad)
    with pytest.raises(IntegrityError):
        await db_session.flush()
    await db_session.rollback()

    stored = await db_session.get(TutorConversation, conversation_id)
    assert stored is not None
    await db_session.delete(stored)
    await db_session.flush()
    assert await db_session.scalar(select(TutorMessage)) is None


@pytest.mark.asyncio
async def test_tutor_conversation_flow_with_rag_and_fake_llm(
    db_session: AsyncSession, tmp_path: Path
) -> None:
    from app.application.ports.llm import LlmMessage
    from app.application.prompts import TUTOR_PROMPT_VERSION
    from app.application.use_cases.indexing import IndexLessonContent, SearchContent
    from app.application.use_cases.tutor import SendTutorMessage
    from app.domain.exceptions.catalog import CatalogNotFoundError
    from app.infrastructure.db.repositories.content_index_repository import (
        SqlAlchemyContentIndexRepository,
    )
    from app.infrastructure.db.repositories.tutor_repository import SqlAlchemyTutorRepository
    from app.infrastructure.embeddings import FakeEmbeddings
    from app.infrastructure.llm import FakeLlmAdapter

    _write_content(tmp_path)
    await SqlAlchemyContentImportRepository(db_session).import_lessons(load_content(tmp_path))
    user = User(email="tutor-flow@example.com", display_name="Tutor Flow", role="learner")
    other = User(email="tutor-other@example.com", display_name="Other", role="learner")
    db_session.add_all([user, other])
    await db_session.commit()
    user_id, other_id = user.id, other.id

    embeddings = FakeEmbeddings()
    index_repository = SqlAlchemyContentIndexRepository(db_session)
    lesson = await db_session.scalar(select(Lesson).where(Lesson.slug == "first-lesson"))
    assert lesson is not None
    await IndexLessonContent(index_repository, embeddings).execute(
        lesson.id, "uz", "Birinchi dars", "O'zgaruvchi qiymat saqlaydigan nomli quti."
    )
    await db_session.commit()

    tutor_repository = SqlAlchemyTutorRepository(db_session)
    conversation = await tutor_repository.create_conversation(
        user_id, "ai-basics", "intro", "first-lesson"
    )
    send = SendTutorMessage(
        tutor_repository,
        FakeLlmAdapter(),
        SearchContent(index_repository, embeddings),
    )
    reply = await send.execute(user_id, conversation.id, "O'zgaruvchi nima?", locale="uz")
    await db_session.commit()

    assert reply.role == "assistant"
    assert reply.prompt_version == TUTOR_PROMPT_VERSION
    assert reply.tokens_used > 0

    from datetime import UTC, datetime

    start_of_day = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
    assert await tutor_repository.sum_today_tokens(user_id, start_of_day) == reply.tokens_used

    detail = await tutor_repository.get_conversation(conversation.id, user_id)
    assert [message.role for message in detail.messages] == ["user", "assistant"]

    with pytest.raises(CatalogNotFoundError):
        await tutor_repository.get_conversation(conversation.id, other_id)

    captured: list[LlmMessage] = []

    class _CapturingLlm(FakeLlmAdapter):
        async def complete(self, messages, *, max_tokens: int = 800):  # type: ignore[override]
            captured.extend(messages)
            return await super().complete(messages, max_tokens=max_tokens)

    await SendTutorMessage(
        tutor_repository,
        _CapturingLlm(),
        SearchContent(index_repository, embeddings),
    ).execute(user_id, conversation.id, "Yana yozing", locale="uz")
    await db_session.commit()
    assert "O'zgaruvchi qiymat saqlaydigan nomli quti." in captured[0].content
    assert "Yordam darajasi 2" in captured[0].content
