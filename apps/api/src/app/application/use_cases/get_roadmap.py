from app.application.dto.locale import Locale
from app.application.dto.roadmap import RoadmapGraph
from app.application.ports.roadmap_repository import RoadmapRepository


class GetRoadmap:
    def __init__(self, roadmap: RoadmapRepository) -> None:
        self._roadmap = roadmap

    async def execute(self, locale: Locale) -> RoadmapGraph:
        return await self._roadmap.get_graph(locale)
