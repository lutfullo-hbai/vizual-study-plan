from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.import_history import ContentImportPage, ContentImportRecord
from app.domain.exceptions.catalog import CatalogNotFoundError
from app.infrastructure.db.models import ContentImport, uuid_pk


class SqlAlchemyImportHistoryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def begin(
        self, commit_sha: str, idempotency_key: str, requested_by: UUID
    ) -> tuple[ContentImportRecord, bool]:
        import_id = uuid_pk()
        statement = (
            insert(ContentImport)
            .values(
                id=import_id,
                requested_by=requested_by,
                commit_sha=commit_sha,
                idempotency_key=idempotency_key,
                status="running",
                stats={},
            )
            .on_conflict_do_nothing(constraint="uq_content_imports_idempotency_key")
            .returning(ContentImport.id)
        )
        inserted_id = await self._session.scalar(statement)
        if inserted_id is not None:
            record = await self._session.get(ContentImport, import_id)
            if record is None:
                raise RuntimeError("New content import history record could not be loaded.")
            return self._record(record), True
        record = await self._session.scalar(
            select(ContentImport).where(ContentImport.idempotency_key == idempotency_key)
        )
        if record is None:
            raise RuntimeError("Conflicting content import history record could not be loaded.")
        return self._record(record), False

    async def succeed(self, import_id: UUID, stats: dict[str, int]) -> ContentImportRecord:
        record = await self._required(import_id)
        record.status = "succeeded"
        record.stats = stats
        record.finished_at = datetime.now(UTC)
        return self._record(record)

    async def fail(self, import_id: UUID) -> None:
        record = await self._required(import_id)
        record.status = "failed"
        record.stats = {}
        record.finished_at = datetime.now(UTC)

    async def list_imports(self, cursor: UUID | None, limit: int) -> ContentImportPage:
        statement = select(ContentImport).order_by(ContentImport.id.desc()).limit(limit + 1)
        if cursor is not None:
            statement = statement.where(ContentImport.id < cursor)
        records = list((await self._session.scalars(statement)).all())
        has_next = len(records) > limit
        items = records[:limit]
        return ContentImportPage(
            items=[self._record(record) for record in items],
            next_cursor=str(items[-1].id) if has_next else None,
        )

    async def _required(self, import_id: UUID) -> ContentImport:
        record = await self._session.get(ContentImport, import_id)
        if record is None:
            raise CatalogNotFoundError("content import", str(import_id))
        return record

    @staticmethod
    def _record(record: ContentImport) -> ContentImportRecord:
        return ContentImportRecord(
            id=record.id,
            requested_by=record.requested_by,
            commit_sha=record.commit_sha,
            status=record.status,
            stats=record.stats,
            created_at=record.created_at,
            finished_at=record.finished_at,
        )
