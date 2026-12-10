from typing import Any

from pydantic import BaseModel, ConfigDict


class CursorPageOut[ItemT: BaseModel](BaseModel):
    items: list[ItemT]
    next_cursor: str | None


class TrackOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    slug: str
    title: str
    description: str
    order_no: int


class ModuleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    slug: str
    track_slug: str
    title: str
    description: str
    order_no: int


class LessonOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    slug: str
    module_slug: str
    title: str
    summary: str
    order_no: int
    estimated_minutes: int


class LessonDetailOut(LessonOut):
    body_mdx: str
    scene_key: str | None
    scene: dict[str, Any] | None = None
