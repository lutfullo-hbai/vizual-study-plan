import json
from collections.abc import AsyncIterator
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from fastapi.responses import StreamingResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.auth import AuthUser
from app.domain.exceptions.auth import InvalidAccessTokenError
from app.infrastructure.db.session import get_db_session
from app.interfaces.http.dependencies import (
    TutorUseCases,
    UserProfileUseCases,
    get_tutor_use_cases,
    get_user_profile_use_cases,
)
from app.interfaces.http.schemas.tutor import (
    SendTutorMessageRequest,
    TutorConversationDetailOut,
    TutorConversationOut,
    TutorMessageOut,
)

router = APIRouter(prefix="/api/v1", tags=["tutor"])
DbSession = Annotated[AsyncSession, Depends(get_db_session)]
bearer_scheme = HTTPBearer(auto_error=False)
BearerCredentials = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)]
ProfileCases = Annotated[UserProfileUseCases, Depends(get_user_profile_use_cases)]
TutorCases = Annotated[TutorUseCases, Depends(get_tutor_use_cases)]


async def _current_user(credentials: BearerCredentials, profile_cases: ProfileCases) -> AuthUser:
    if credentials is None:
        raise InvalidAccessTokenError()
    return await profile_cases.get_profile.execute(credentials.credentials)


@router.post(
    "/tracks/{track_slug}/modules/{module_slug}/lessons/{lesson_slug}/tutor/conversations",
    response_model=TutorConversationOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_tutor_conversation(
    track_slug: str,
    module_slug: str,
    lesson_slug: str,
    session: DbSession,
    credentials: BearerCredentials,
    profile_cases: ProfileCases,
    tutor_cases: TutorCases,
) -> TutorConversationOut:
    user = await _current_user(credentials, profile_cases)
    conversation = await tutor_cases.create_conversation.execute(
        user.id, track_slug, module_slug, lesson_slug
    )
    await session.commit()
    return TutorConversationOut.model_validate(conversation, from_attributes=True)


@router.get(
    "/tutor/conversations/{conversation_id}",
    response_model=TutorConversationDetailOut,
)
async def get_tutor_conversation(
    conversation_id: UUID,
    credentials: BearerCredentials,
    profile_cases: ProfileCases,
    tutor_cases: TutorCases,
) -> TutorConversationDetailOut:
    user = await _current_user(credentials, profile_cases)
    detail = await tutor_cases.get_conversation.execute(user.id, conversation_id)
    return TutorConversationDetailOut.model_validate(detail, from_attributes=True)


@router.post(
    "/tutor/conversations/{conversation_id}/messages",
    response_model=TutorMessageOut,
    status_code=status.HTTP_201_CREATED,
)
async def send_tutor_message(
    conversation_id: UUID,
    payload: SendTutorMessageRequest,
    session: DbSession,
    credentials: BearerCredentials,
    profile_cases: ProfileCases,
    tutor_cases: TutorCases,
) -> TutorMessageOut:
    user = await _current_user(credentials, profile_cases)
    message = await tutor_cases.send_message.execute(
        user.id, conversation_id, payload.content, locale=user.locale
    )
    await session.commit()
    return TutorMessageOut.model_validate(message, from_attributes=True)


@router.post("/tutor/conversations/{conversation_id}/messages/stream")
async def stream_tutor_message(
    conversation_id: UUID,
    payload: SendTutorMessageRequest,
    session: DbSession,
    credentials: BearerCredentials,
    profile_cases: ProfileCases,
    tutor_cases: TutorCases,
) -> StreamingResponse:
    user = await _current_user(credentials, profile_cases)
    message = await tutor_cases.send_message.execute(
        user.id, conversation_id, payload.content, locale=user.locale
    )
    await session.commit()

    async def events() -> AsyncIterator[str]:
        yield f"event: delta\ndata: {json.dumps({'text': message.content}, ensure_ascii=False)}\n\n"
        done_payload = json.dumps(
            {"message_id": str(message.id), "tokens_used": message.tokens_used},
            ensure_ascii=False,
        )
        yield f"event: done\ndata: {done_payload}\n\n"

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
