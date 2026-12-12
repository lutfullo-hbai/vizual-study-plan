from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

MAX_DAILY_GOAL_LESSONS = 2_147_483_647
Locale = Literal["uz", "ru", "en"]


class UserProfilePatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    display_name: str | None = Field(default=None, min_length=1, max_length=120)
    locale: Locale | None = None
    daily_goal_lessons: int | None = Field(
        default=None, ge=1, le=MAX_DAILY_GOAL_LESSONS
    )

    @field_validator("display_name")
    @classmethod
    def validate_display_name(cls, value: str | None) -> str | None:
        normalized = value.strip() if value is not None else None
        if normalized == "":
            raise ValueError("display_name must not be blank")
        return normalized

    @model_validator(mode="after")
    def validate_non_empty_patch(self) -> "UserProfilePatch":
        if all(
            value is None
            for value in (self.display_name, self.locale, self.daily_goal_lessons)
        ):
            raise ValueError("At least one profile field must be provided.")
        return self


class UserProfileOut(BaseModel):
    id: UUID
    email: EmailStr
    display_name: str
    locale: str
    daily_goal_lessons: int
    role: str
