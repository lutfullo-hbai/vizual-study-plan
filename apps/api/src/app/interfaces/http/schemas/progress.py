from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class LessonProgressOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    track_slug: str
    module_slug: str
    lesson_slug: str
    status: str
    time_spent_s: int
    started_at: datetime | None
    completed_at: datetime | None
    feynman_text: str | None = None


class UserProgressOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    completed_count: int
    total_count: int
    percent: int
    lessons: list[LessonProgressOut]


class UpdateLessonProgressRequest(BaseModel):
    status: Literal["not_started", "in_progress", "completed"] | None = None
    time_spent_s: int = Field(default=0, ge=0, le=604800)
    feynman_text: str | None = Field(default=None, max_length=500)


class StreakOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    current: int
    longest: int
    last_active_date: date | None


class AchievementOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str
    title: str
    earned_at: datetime | None = None
