from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True)
class StreakState:
    current: int
    longest: int
    last_active_date: date | None


def next_streak(state: StreakState, today: date) -> StreakState:
    last = state.last_active_date
    if last is None:
        return StreakState(current=1, longest=max(1, state.longest), last_active_date=today)
    if today <= last:
        return state
    current = state.current + 1 if today == last + timedelta(days=1) else 1
    return StreakState(
        current=current,
        longest=max(state.longest, current),
        last_active_date=today,
    )
