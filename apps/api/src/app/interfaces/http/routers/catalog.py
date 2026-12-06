from typing import Annotated

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.catalog import CURSOR_PATTERN, CursorPage
from app.application.use_cases.list_lessons import ListLessons
from app.application.use_cases.list_modules import ListModules
from app.application.use_cases.list_tracks import ListTracks
from app.infrastructure.db.repositories.content_repository import SqlAlchemyContentRepository
from app.infrastructure.db.session import get_db_session
from app.interfaces.http.schemas.catalog import (
    CursorPageOut,
    LessonOut,
    ModuleOut,
    TrackOut,
)

router = APIRouter(prefix="/api/v1", tags=["catalog"])
DbSession = Annotated[AsyncSession, Depends(get_db_session)]
Cursor = Annotated[str | None, Query(pattern=f"^{CURSOR_PATTERN}$")]
Limit = Annotated[int, Query(ge=1, le=100)]


def _repo(session: DbSession) -> SqlAlchemyContentRepository:
    return SqlAlchemyContentRepository(session)


def _page_out[ItemIn, ItemOut: BaseModel](
    page: CursorPage[ItemIn], schema: type[ItemOut]
) -> CursorPageOut[ItemOut]:
    return CursorPageOut[ItemOut](
        items=[schema.model_validate(item, from_attributes=True) for item in page.items],
        next_cursor=page.next_cursor,
    )


@router.get("/tracks", response_model=CursorPageOut[TrackOut])
async def list_tracks(
    session: DbSession, cursor: Cursor = None, limit: Limit = 20
) -> CursorPageOut[TrackOut]:
    page = await ListTracks(_repo(session)).execute(cursor, limit)
    return _page_out(page, TrackOut)


@router.get("/tracks/{track_slug}/modules", response_model=CursorPageOut[ModuleOut])
async def list_modules(
    track_slug: str, session: DbSession, cursor: Cursor = None, limit: Limit = 20
) -> CursorPageOut[ModuleOut]:
    page = await ListModules(_repo(session)).execute(track_slug, cursor, limit)
    return _page_out(page, ModuleOut)


@router.get("/modules/{module_slug}/lessons", response_model=CursorPageOut[LessonOut])
async def list_lessons(
    module_slug: str, session: DbSession, cursor: Cursor = None, limit: Limit = 20
) -> CursorPageOut[LessonOut]:
    page = await ListLessons(_repo(session)).execute(module_slug, cursor, limit)
    return _page_out(page, LessonOut)
