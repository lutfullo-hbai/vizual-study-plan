import pytest

from app.infrastructure.db.uow import UnitOfWork


class FakeSession:
    def __init__(self) -> None:
        self.committed = False
        self.rolled_back = False
        self.closed = False

    async def commit(self) -> None:
        self.committed = True

    async def rollback(self) -> None:
        self.rolled_back = True

    async def close(self) -> None:
        self.closed = True


@pytest.mark.asyncio
async def test_unit_of_work_commit_and_rollback() -> None:
    session = FakeSession()
    uow = UnitOfWork(session)  # type: ignore[arg-type]

    await uow.commit()
    await uow.rollback()

    assert session.committed is True
    assert session.rolled_back is True
