from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

import pytest

from app.application.dto.import_history import ContentImportRecord
from app.application.use_cases.run_content_import import RunContentImport
from app.domain.exceptions.import_history import ContentImportFailedError, ContentImportSourceError


def _record(status: str = "running") -> ContentImportRecord:
    return ContentImportRecord(uuid4(), uuid4(), "a" * 40, status, {}, datetime.now(UTC), None)


def _use_case(
    source: Mock, importer: SimpleNamespace, record: ContentImportRecord
) -> tuple[RunContentImport, SimpleNamespace, SimpleNamespace]:
    history = SimpleNamespace(
        begin=AsyncMock(return_value=(record, True)),
        succeed=AsyncMock(return_value=record),
        fail=AsyncMock(),
    )
    uow = SimpleNamespace(commit=AsyncMock(), rollback=AsyncMock())
    return RunContentImport(source, importer, history, uow), history, uow


@pytest.mark.asyncio
async def test_run_import_completes_and_replays_idempotently() -> None:
    started, completed = _record(), _record("succeeded")
    source = Mock(load=Mock(return_value=[]))
    importer = SimpleNamespace(import_lessons=AsyncMock(return_value={"created": 1}))
    use_case, history, uow = _use_case(source, importer, started)
    history.begin = AsyncMock(side_effect=[(started, True), (completed, False)])
    history.succeed = AsyncMock(return_value=completed)

    assert (
        await use_case.execute("a" * 40, "key-123456", started.requested_by)
    ).status == "succeeded"
    assert await use_case.execute("a" * 40, "key-123456", started.requested_by) == completed
    assert importer.import_lessons.await_count == 1
    assert uow.commit.await_count == 2


@pytest.mark.parametrize(
    ("source_error", "import_error", "expected_error"),
    [
        (ContentImportSourceError("invalid content"), None, ContentImportFailedError),
        (None, RuntimeError("database unavailable"), RuntimeError),
    ],
)
@pytest.mark.asyncio
async def test_run_import_records_failure_and_rolls_back(
    source_error, import_error, expected_error
):
    record = _record()
    source = Mock(load=Mock(return_value=[], side_effect=source_error))
    importer = SimpleNamespace(import_lessons=AsyncMock(side_effect=import_error))
    use_case, history, uow = _use_case(source, importer, record)

    with pytest.raises(expected_error):
        await use_case.execute("a" * 40, "key-123456", record.requested_by)

    history.fail.assert_awaited_once_with(record.id)
    uow.rollback.assert_awaited_once()
    assert uow.commit.await_count == 2
