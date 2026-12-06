from typing import Literal

from pydantic import BaseModel, ConfigDict


class RoadmapNodeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    type: Literal["track", "module", "lesson"]
    slug: str
    title: str
    order_no: int
    estimated_minutes: int | None


class RoadmapEdgeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    source: str
    target: str
    type: Literal["contains", "prerequisite"]


class RoadmapOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    nodes: list[RoadmapNodeOut]
    edges: list[RoadmapEdgeOut]
