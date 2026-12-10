from datetime import datetime
from typing import Protocol
from uuid import UUID

from app.application.dto.tutor import (
    TutorConversationDetailOut,
    TutorConversationOut,
    TutorMessageOut,
)


class TutorRepository(Protocol):
    async def create_conversation(
        self, user_id: UUID, track_slug: str, module_slug: str, lesson_slug: str
    ) -> TutorConversationOut: ...

    async def get_conversation(
        self, conversation_id: UUID, user_id: UUID
    ) -> TutorConversationDetailOut: ...

    async def add_message(
        self,
        conversation_id: UUID,
        *,
        role: str,
        content: str,
        tokens_used: int = 0,
        prompt_version: str | None = None,
    ) -> TutorMessageOut: ...

    async def list_recent_messages(
        self, conversation_id: UUID, limit: int = 10
    ) -> list[TutorMessageOut]: ...

    async def count_completed_lessons(self, user_id: UUID) -> int: ...

    async def sum_today_tokens(self, user_id: UUID, since: datetime) -> int: ...
