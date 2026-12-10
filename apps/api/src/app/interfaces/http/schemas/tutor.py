from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TutorConversationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lesson_id: UUID | None
    created_at: datetime


class TutorMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    conversation_id: UUID
    role: str
    content: str
    tokens_used: int
    prompt_version: str | None
    created_at: datetime


class TutorConversationDetailOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    conversation: TutorConversationOut
    messages: list[TutorMessageOut]


class SendTutorMessageRequest(BaseModel):
    content: str = Field(min_length=1, max_length=4000)
