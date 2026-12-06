from typing import Protocol

from app.application.dto.roadmap import RoadmapGraph


class RoadmapRepository(Protocol):
    async def get_graph(self) -> RoadmapGraph: ...
