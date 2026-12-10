from collections.abc import AsyncIterator, Iterator
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from testcontainers.community.postgres import PostgresContainer

from app.infrastructure.db.base import Base
from app.infrastructure.db.models import User
from app.infrastructure.db.repositories.auth_repository import SqlAlchemyAuthRepository

pytestmark = pytest.mark.integration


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
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    try:
        async with session_factory() as session:
            yield session
    finally:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
        await engine.dispose()


@pytest.mark.asyncio
async def test_auth_repository_reads_user_from_postgres(db_session: AsyncSession) -> None:
    user_id = uuid4()
    db_session.add(
        User(
            id=user_id,
            email="integration@example.com",
            password_hash="hashed-password",
            display_name="Integration learner",
        )
    )
    await db_session.commit()

    user = await SqlAlchemyAuthRepository(db_session).get_user_by_email("integration@example.com")

    assert user is not None
    assert user.id == user_id
    assert user.daily_goal_lessons == 1


@pytest.mark.asyncio
async def test_auth_repository_creates_uuid_v7_user(db_session: AsyncSession) -> None:
    user = await SqlAlchemyAuthRepository(db_session).create_user(
        email="generated-id@example.com",
        password_hash="hashed-password",
        display_name="Generated ID",
    )

    assert user.id.version == 7


@pytest.mark.asyncio
async def test_auth_repository_updates_profile_in_postgres(db_session: AsyncSession) -> None:
    user_id = uuid4()
    db_session.add(
        User(
            id=user_id,
            email="profile@example.com",
            password_hash="hashed-password",
            display_name="Before",
        )
    )
    await db_session.commit()

    updated = await SqlAlchemyAuthRepository(db_session).update_user_profile(
        user_id,
        display_name="After",
        locale="en",
        daily_goal_lessons=4,
    )
    await db_session.commit()

    assert updated is not None
    assert updated.display_name == "After"
    assert updated.locale == "en"
    assert updated.daily_goal_lessons == 4
