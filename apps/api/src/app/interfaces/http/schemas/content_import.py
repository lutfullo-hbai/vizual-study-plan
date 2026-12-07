from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ContentImportRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    commit_sha: str = Field(pattern=r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")


class ContentImportOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    requested_by: UUID
    commit_sha: str
    status: Literal["running", "succeeded", "failed"]
    stats: dict[str, int]
    created_at: datetime
    finished_at: datetime | None


class ContentImportPageOut(BaseModel):
    items: list[ContentImportOut]
    next_cursor: str | None
