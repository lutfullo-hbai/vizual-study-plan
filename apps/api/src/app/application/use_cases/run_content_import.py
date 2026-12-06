from uuid import UUID

from app.application.dto.import_history import ContentImportRecord
from app.application.ports.import_history import (
    ContentBundleSource,
    ContentImporter,
    ContentImportUnitOfWork,
    ImportHistoryRepository,
)
from app.domain.exceptions.import_history import (
    ContentImportConflictError,
    ContentImportFailedError,
    ContentImportSourceError,
)


class RunContentImport:
    def __init__(
        self,
        source: ContentBundleSource,
        importer: ContentImporter,
        history: ImportHistoryRepository,
        uow: ContentImportUnitOfWork,
    ) -> None:
        self._source = source
        self._importer = importer
        self._history = history
        self._uow = uow

    async def execute(
        self, commit_sha: str, idempotency_key: str, requested_by: UUID
    ) -> ContentImportRecord:
        record, created = await self._history.begin(commit_sha, idempotency_key, requested_by)
        if not created:
            return self._replay(record, commit_sha)
        await self._uow.commit()
        try:
            stats = await self._importer.import_lessons(self._source.load())
            completed = await self._history.succeed(record.id, stats)
            await self._uow.commit()
            return completed
        except ContentImportSourceError as error:
            await self._mark_failed(record.id)
            raise ContentImportFailedError(record.id, str(error)) from error
        except Exception:
            await self._mark_failed(record.id)
            raise

    async def _mark_failed(self, import_id: UUID) -> None:
        await self._uow.rollback()
        await self._history.fail(import_id)
        await self._uow.commit()

    @staticmethod
    def _replay(record: ContentImportRecord, commit_sha: str) -> ContentImportRecord:
        if record.commit_sha != commit_sha:
            raise ContentImportConflictError("Idempotency-Key was already used for another commit.")
        if record.status == "running":
            raise ContentImportConflictError("This content import is already running.")
        if record.status == "failed":
            raise ContentImportFailedError(record.id, "The import failed.")
        return record
