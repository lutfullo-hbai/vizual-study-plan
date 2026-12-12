from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class TutorConversationOut:
    id: UUID
    lesson_id: UUID | None
    created_at: datetime


@dataclass(frozen=True)
class TutorMessageOut:
    id: UUID
    conversation_id: UUID
    role: str
    content: str
    tokens_used: int
    prompt_version: str | None
    created_at: datetime


@dataclass(frozen=True)
class TutorConversationDetailOut:
    conversation: TutorConversationOut
    messages: list[TutorMessageOut] = field(default_factory=list)
