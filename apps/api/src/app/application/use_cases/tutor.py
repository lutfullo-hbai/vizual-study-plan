from uuid import UUID

from app.application.dto.tutor import (
    TutorConversationDetailOut,
    TutorConversationOut,
    TutorMessageOut,
)
from app.application.ports.llm import LlmMessage, LlmPort
from app.application.ports.tutor_repository import TutorRepository
from app.application.prompts import (
    TUTOR_PROMPT_VERSION,
    build_tutor_messages,
    help_level_for_attempts,
)
from app.application.use_cases.indexing import SearchContent


class CreateTutorConversation:
    def __init__(self, tutor: TutorRepository) -> None:
        self._tutor = tutor

    async def execute(
        self, user_id: UUID, track_slug: str, module_slug: str, lesson_slug: str
    ) -> TutorConversationOut:
        return await self._tutor.create_conversation(user_id, track_slug, module_slug, lesson_slug)


class GetTutorConversation:
    def __init__(self, tutor: TutorRepository) -> None:
        self._tutor = tutor

    async def execute(self, user_id: UUID, conversation_id: UUID) -> TutorConversationDetailOut:
        return await self._tutor.get_conversation(conversation_id, user_id)


class SendTutorMessage:
    def __init__(
        self,
        tutor: TutorRepository,
        llm: LlmPort,
        search: SearchContent,
    ) -> None:
        self._tutor = tutor
        self._llm = llm
        self._search = search

    async def execute(
        self,
        user_id: UUID,
        conversation_id: UUID,
        content: str,
        *,
        locale: str,
    ) -> TutorMessageOut:
        detail = await self._tutor.get_conversation(conversation_id, user_id)
        await self._tutor.add_message(conversation_id, role="user", content=content)

        chunks = await self._search.execute(content, locale=locale, limit=3)
        completed = await self._tutor.count_completed_lessons(user_id)
        history = [
            LlmMessage(role=message.role, content=message.content)  # type: ignore[arg-type]
            for message in detail.messages[-9:]
            if message.role in {"user", "assistant"}
        ]
        history.append(LlmMessage(role="user", content=content))
        messages = build_tutor_messages(
            history=history,
            context_chunks=chunks,
            completed_lessons=completed,
            locale=locale,
            help_level=help_level_for_attempts(
                sum(1 for message in detail.messages if message.role == "user") + 1
            ),
        )

        completion = await self._llm.complete(messages)
        return await self._tutor.add_message(
            conversation_id,
            role="assistant",
            content=completion.text,
            tokens_used=completion.total_tokens,
            prompt_version=TUTOR_PROMPT_VERSION,
        )
