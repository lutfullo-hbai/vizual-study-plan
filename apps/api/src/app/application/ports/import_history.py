from typing import Protocol
from uuid import UUID

from app.application.dto.content_import import LessonBundle
from app.application.dto.import_history import ContentImportPage, ContentImportRecord


class ContentBundleSource(Protocol):
    def load(self) -> list[LessonBundle]: ...


class ContentImporter(Protocol):
    async def import_lessons(self, bundles: list[LessonBundle]) -> dict[str, int]: ...


class ImportHistoryRepository(Protocol):
    async def begin(
        self, commit_sha: str, idempotency_key: str, requested_by: UUID
    ) -> tuple[ContentImportRecord, bool]: ...

    async def succeed(self, import_id: UUID, stats: dict[str, int]) -> ContentImportRecord: ...

    async def fail(self, import_id: UUID) -> None: ...

    async def list_imports(self, cursor: UUID | None, limit: int) -> ContentImportPage: ...


class ContentImportUnitOfWork(Protocol):
    async def commit(self) -> None: ...

    async def rollback(self) -> None: ...
