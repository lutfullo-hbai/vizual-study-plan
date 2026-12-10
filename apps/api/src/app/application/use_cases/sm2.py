from dataclasses import dataclass
from datetime import datetime, timedelta

MINIMUM_EASE = 1.3
DEFAULT_EASE = 2.5


@dataclass(frozen=True)
class ReviewState:
    ease: float = DEFAULT_EASE
    interval_days: int = 0
    repetitions: int = 0


@dataclass(frozen=True)
class ReviewOutcome:
    state: ReviewState
    due_at: datetime


def apply_review(state: ReviewState, quality: int, now: datetime) -> ReviewOutcome:
    """One SM-2 step. Quality ranges 0 (again) to 5 (easy)."""
    if not 0 <= quality <= 5:
        raise ValueError("quality must be between 0 and 5")

    ease = state.ease + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    ease = max(MINIMUM_EASE, ease)

    if quality < 3:
        repetitions = 0
        interval_days = 1
    else:
        repetitions = state.repetitions + 1
        if repetitions == 1:
            interval_days = 1
        elif repetitions == 2:
            interval_days = 6
        else:
            interval_days = round(state.interval_days * ease)

    next_state = ReviewState(ease=ease, interval_days=interval_days, repetitions=repetitions)
    return ReviewOutcome(state=next_state, due_at=now + timedelta(days=interval_days))
