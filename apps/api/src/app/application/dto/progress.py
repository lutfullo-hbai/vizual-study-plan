from dataclasses import dataclass, field
from datetime import date, datetime


@dataclass(frozen=True)
class LessonProgressOut:
    track_slug: str
    module_slug: str
    lesson_slug: str
    status: str
    time_spent_s: int
    started_at: datetime | None = None
    completed_at: datetime | None = None
    feynman_text: str | None = None


@dataclass(frozen=True)
class UserProgressOut:
    completed_count: int
    total_count: int
    percent: int
    lessons: list[LessonProgressOut] = field(default_factory=list)


@dataclass(frozen=True)
class StreakOut:
    current: int
    longest: int
    last_active_date: date | None


@dataclass(frozen=True)
class AchievementOut:
    code: str
    title: str
    earned_at: datetime | None = None
