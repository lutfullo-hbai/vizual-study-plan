from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True, slots=True)
class ContentImportRecord:
    id: UUID
    requested_by: UUID
    commit_sha: str
    status: str
    stats: dict[str, int]
    created_at: datetime
    finished_at: datetime | None


@dataclass(frozen=True, slots=True)
class ContentImportPage:
    items: list[ContentImportRecord]
    next_cursor: str | None
