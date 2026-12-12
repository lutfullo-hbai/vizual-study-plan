from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ReviewCardOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    question_id: str
    prompt: str
    explanation: str
    correct_option_texts: list[str]
    ease: float
    interval_days: int
    due_at: datetime | None
    repetitions: int


class GradeReviewRequest(BaseModel):
    quality: int = Field(ge=0, le=5)
