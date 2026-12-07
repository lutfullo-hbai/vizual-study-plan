from uuid import UUID

from app.application.dto.import_history import ContentImportPage
from app.application.ports.import_history import ImportHistoryRepository


class ListContentImports:
    def __init__(self, history: ImportHistoryRepository) -> None:
        self._history = history

    async def execute(self, cursor: UUID | None, limit: int) -> ContentImportPage:
        return await self._history.list_imports(cursor, limit)
