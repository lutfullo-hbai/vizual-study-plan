from collections.abc import AsyncIterator, Iterator
from pathlib import Path

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from testcontainers.community.postgres import PostgresContainer

from app.infrastructure.db.base import Base
from app.infrastructure.db.models import Lesson, LessonTranslation
from app.infrastructure.db.repositories.content_import_repository import (
    SqlAlchemyContentImportRepository,
)
from app.scripts.content_source import load_content

pytestmark = pytest.mark.integration


@pytest.fixture(scope="session")
def postgres_url() -> Iterator[str]:
    with PostgresContainer("postgres:16-alpine") as postgres:
        yield postgres.get_connection_url(driver="asyncpg")


@pytest.fixture()
async def db_session(postgres_url: str) -> AsyncIterator[AsyncSession]:
    engine = create_async_engine(postgres_url)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    try:
        async with factory() as session:
            yield session
    finally:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
        await engine.dispose()


def _write_content(root: Path, body: str = "Dars matni.") -> None:
    lesson_dir = root / "ai-basics" / "intro" / "first-lesson"
    lesson_dir.mkdir(parents=True, exist_ok=True)
    (root / "ai-basics" / "track.yaml").write_text(
        "slug: ai-basics\ntitle: AI asoslari\nsummary: Kirish\norder: 0\nstatus: draft\n",
        encoding="utf-8",
    )
    (root / "ai-basics" / "intro" / "module.yaml").write_text(
        "slug: intro\ntitle: Kirish\nsummary: Boshlanish\norder: 0\n"
        "estimatedMinutes: 8\nlevel: beginner\nstatus: draft\n",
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
        "quiz.yaml": "{}",
        "practice.py": "answer = 1\n",
        "glossary.yaml": "{}",
    }.items():
        (lesson_dir / name).write_text(contents, encoding="utf-8")


@pytest.mark.asyncio
async def test_import_is_idempotent_and_updates_changed_content(
    db_session: AsyncSession, tmp_path: Path
) -> None:
    _write_content(tmp_path)
    first = load_content(tmp_path)
    repository = SqlAlchemyContentImportRepository(db_session)

    assert await repository.import_lessons(first) == dict(created=1, updated=0, unchanged=0)
    await db_session.commit()
    assert await repository.import_lessons(first) == dict(created=0, updated=0, unchanged=1)
    _write_content(tmp_path, body="Yangilangan dars matni.")
    changed = load_content(tmp_path)
    assert await repository.import_lessons(changed) == dict(created=0, updated=1, unchanged=0)
    await db_session.commit()
    lesson = await db_session.scalar(select(Lesson))
    assert lesson is not None
    assert lesson.version == 2
    translation = await db_session.scalar(select(LessonTranslation))
    assert translation is not None
    assert translation.body_mdx == "Yangilangan dars matni.\n"
