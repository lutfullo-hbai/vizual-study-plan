from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True)
class ReviewCardOut:
    id: str
    question_id: str
    prompt: str
    explanation: str
    correct_option_texts: list[str] = field(default_factory=list)
    ease: float = 2.5
    interval_days: int = 0
    due_at: datetime | None = None
    repetitions: int = 0
