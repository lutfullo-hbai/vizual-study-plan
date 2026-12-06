from pydantic import BaseModel, ConfigDict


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
