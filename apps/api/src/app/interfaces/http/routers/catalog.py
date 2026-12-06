from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.use_cases.list_lessons import ListLessons
from app.application.use_cases.list_modules import ListModules
from app.application.use_cases.list_tracks import ListTracks
from app.infrastructure.db.repositories.content_repository import SqlAlchemyContentRepository
from app.infrastructure.db.session import get_db_session
from app.interfaces.http.schemas.catalog import LessonOut, ModuleOut, TrackOut

router = APIRouter(prefix="/api/v1", tags=["catalog"])
DbSession = Annotated[AsyncSession, Depends(get_db_session)]


def _repo(session: DbSession) -> SqlAlchemyContentRepository:
    return SqlAlchemyContentRepository(session)


@router.get("/tracks", response_model=list[TrackOut])
async def list_tracks(session: DbSession) -> list[TrackOut]:
    items = await ListTracks(_repo(session)).execute()
    return [TrackOut.model_validate(item, from_attributes=True) for item in items]


@router.get("/tracks/{track_slug}/modules", response_model=list[ModuleOut])
async def list_modules(track_slug: str, session: DbSession) -> list[ModuleOut]:
    items = await ListModules(_repo(session)).execute(track_slug)
    return [ModuleOut.model_validate(item, from_attributes=True) for item in items]


@router.get("/modules/{module_slug}/lessons", response_model=list[LessonOut])
async def list_lessons(module_slug: str, session: DbSession) -> list[LessonOut]:
    items = await ListLessons(_repo(session)).execute(module_slug)
    return [LessonOut.model_validate(item, from_attributes=True) for item in items]
