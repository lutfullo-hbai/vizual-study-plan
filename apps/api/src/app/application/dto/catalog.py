from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class TrackSummary:
    slug: str
    title: str
    description: str
    order_no: int


@dataclass(frozen=True, slots=True)
class ModuleSummary:
    slug: str
    track_slug: str
    title: str
    description: str
    order_no: int


@dataclass(frozen=True, slots=True)
class LessonSummary:
    slug: str
    module_slug: str
    title: str
    summary: str
    order_no: int
    estimated_minutes: int
