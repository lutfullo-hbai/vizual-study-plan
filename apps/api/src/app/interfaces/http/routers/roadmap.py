from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.use_cases.get_roadmap import GetRoadmap
from app.infrastructure.db.repositories.roadmap_repository import SqlAlchemyRoadmapRepository
from app.infrastructure.db.session import get_db_session
from app.interfaces.http.schemas.roadmap import RoadmapOut

router = APIRouter(prefix="/api/v1", tags=["roadmap"])
DbSession = Annotated[AsyncSession, Depends(get_db_session)]


@router.get("/roadmap", response_model=RoadmapOut)
async def get_roadmap(session: DbSession) -> RoadmapOut:
    graph = await GetRoadmap(SqlAlchemyRoadmapRepository(session)).execute()
    return RoadmapOut.model_validate(graph, from_attributes=True)
