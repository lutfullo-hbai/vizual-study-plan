from datetime import datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.tutor import (
    TutorConversationDetailOut,
    TutorConversationOut,
    TutorMessageOut,
)
from app.domain.exceptions.catalog import CatalogNotFoundError
from app.infrastructure.db.models import Lesson, LessonProgress, Module, Track
from app.infrastructure.db.tutor_models import TutorConversation, TutorMessage


def _to_message_out(message: TutorMessage) -> TutorMessageOut:
    return TutorMessageOut(
        id=message.id,
        conversation_id=message.conversation_id,
        role=message.role,
        content=message.content,
        tokens_used=message.tokens_used,
        prompt_version=message.prompt_version,
        created_at=message.created_at,
    )


def _to_conversation_out(conversation: TutorConversation) -> TutorConversationOut:
    return TutorConversationOut(
        id=conversation.id,
        lesson_id=conversation.lesson_id,
        created_at=conversation.created_at,
    )


class SqlAlchemyTutorRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create_conversation(
        self, user_id: UUID, track_slug: str, module_slug: str, lesson_slug: str
    ) -> TutorConversationOut:
        lesson_id = await self._session.scalar(
            select(Lesson.id)
            .join(Module, Module.id == Lesson.module_id)
            .join(Track, Track.id == Module.track_id)
            .where(
                Track.slug == track_slug,
                Track.is_published.is_(True),
                Track.deleted_at.is_(None),
                Module.slug == module_slug,
                Module.is_published.is_(True),
                Module.deleted_at.is_(None),
                Lesson.slug == lesson_slug,
                Lesson.is_published.is_(True),
                Lesson.deleted_at.is_(None),
            )
        )
        if lesson_id is None:
            raise CatalogNotFoundError("lesson", lesson_slug)
        conversation = TutorConversation(user_id=user_id, lesson_id=lesson_id)
        self._session.add(conversation)
        await self._session.flush()
        return _to_conversation_out(conversation)

    async def _owned_conversation(self, conversation_id: UUID, user_id: UUID) -> TutorConversation:
        conversation = await self._session.scalar(
            select(TutorConversation).where(
                TutorConversation.id == conversation_id,
                TutorConversation.user_id == user_id,
            )
        )
        if conversation is None:
            raise CatalogNotFoundError("tutor_conversation", str(conversation_id))
        return conversation

    async def get_conversation(
        self, conversation_id: UUID, user_id: UUID
    ) -> TutorConversationDetailOut:
        conversation = await self._owned_conversation(conversation_id, user_id)
        messages = await self.list_recent_messages(conversation_id, limit=100)
        return TutorConversationDetailOut(
            conversation=_to_conversation_out(conversation), messages=messages
        )

    async def add_message(
        self,
        conversation_id: UUID,
        *,
        role: str,
        content: str,
        tokens_used: int = 0,
        prompt_version: str | None = None,
    ) -> TutorMessageOut:
        message = TutorMessage(
            conversation_id=conversation_id,
            role=role,
            content=content,
            tokens_used=tokens_used,
            prompt_version=prompt_version,
        )
        self._session.add(message)
        await self._session.flush()
        return _to_message_out(message)

    async def list_recent_messages(
        self, conversation_id: UUID, limit: int = 10
    ) -> list[TutorMessageOut]:
        rows = await self._session.scalars(
            select(TutorMessage)
            .where(TutorMessage.conversation_id == conversation_id)
            .order_by(TutorMessage.created_at.desc(), TutorMessage.id.desc())
            .limit(limit)
        )
        newest_first = [_to_message_out(row) for row in rows]
        return list(reversed(newest_first))

    async def count_completed_lessons(self, user_id: UUID) -> int:
        count = await self._session.scalar(
            select(func.count(LessonProgress.lesson_id)).where(
                LessonProgress.user_id == user_id,
                LessonProgress.status == "completed",
            )
        )
        return int(count or 0)

    async def sum_today_tokens(self, user_id: UUID, since: datetime) -> int:
        total = await self._session.scalar(
            select(func.sum(TutorMessage.tokens_used))
            .join(
                TutorConversation,
                TutorConversation.id == TutorMessage.conversation_id,
            )
            .where(
                TutorConversation.user_id == user_id,
                TutorMessage.role == "assistant",
                TutorMessage.created_at >= since,
            )
        )
        return int(total or 0)
