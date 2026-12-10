from __future__ import annotations

import re
from dataclasses import dataclass

CURSOR_PATTERN = r"(?:0|[1-9][0-9]*):[a-z0-9]+(?:-[a-z0-9]+)*"


@dataclass(frozen=True, slots=True)
class CursorPage[ItemT]:
    items: list[ItemT]
    next_cursor: str | None


@dataclass(frozen=True, slots=True)
class CursorPosition:
    order_no: int
    slug: str

    @classmethod
    def parse(cls, value: str) -> CursorPosition:
        order_value, separator, slug = value.partition(":")
        if not separator or re.fullmatch(CURSOR_PATTERN, value) is None:
            raise ValueError("Invalid catalog cursor")
        return cls(order_no=int(order_value), slug=slug)

    def encode(self) -> str:
        return f"{self.order_no}:{self.slug}"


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


@dataclass(frozen=True, slots=True)
class LessonDetail(LessonSummary):
    body_mdx: str
    scene_key: str | None
    scene: dict[str, object] | None = None
