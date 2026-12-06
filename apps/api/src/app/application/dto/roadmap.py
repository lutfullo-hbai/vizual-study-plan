from dataclasses import dataclass
from typing import Literal

RoadmapNodeType = Literal["track", "module", "lesson"]
RoadmapEdgeType = Literal["contains", "prerequisite"]


@dataclass(frozen=True, slots=True)
class RoadmapNode:
    id: str
    type: RoadmapNodeType
    slug: str
    title: str
    order_no: int
    estimated_minutes: int | None


@dataclass(frozen=True, slots=True)
class RoadmapEdge:
    source: str
    target: str
    type: RoadmapEdgeType


@dataclass(frozen=True, slots=True)
class RoadmapGraph:
    nodes: list[RoadmapNode]
    edges: list[RoadmapEdge]
