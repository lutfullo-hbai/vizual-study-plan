from datetime import date, timedelta

from app.application.use_cases.achievements import earned_codes
from app.application.use_cases.streak_logic import StreakState, next_streak


def test_next_streak_first_activity() -> None:
    today = date(2026, 12, 10)

    result = next_streak(StreakState(0, 0, None), today)

    assert result == StreakState(1, 1, today)


def test_next_streak_consecutive_and_same_day() -> None:
    monday = date(2026, 12, 7)

    assert next_streak(StreakState(2, 4, monday), monday).current == 2
    assert next_streak(StreakState(2, 4, monday), monday + timedelta(days=1)) == StreakState(
        3, 4, monday + timedelta(days=1)
    )


def test_next_streak_gap_resets_but_keeps_longest() -> None:
    monday = date(2026, 12, 7)

    result = next_streak(StreakState(5, 9, monday), monday + timedelta(days=3))

    assert result.current == 1
    assert result.longest == 9


def test_next_streak_ignores_backwards_dates() -> None:
    wednesday = date(2026, 12, 9)
    state = StreakState(3, 3, wednesday)

    assert next_streak(state, wednesday - timedelta(days=1)) == state


def test_earned_codes_thresholds() -> None:
    assert earned_codes(completed_lessons=0, passed_quizzes=0, streak_current=0) == []
    assert earned_codes(completed_lessons=1, passed_quizzes=0, streak_current=0) == ["first-lesson"]
    assert earned_codes(completed_lessons=5, passed_quizzes=1, streak_current=7) == [
        "first-lesson",
        "lessons-5",
        "quiz-pass",
        "streak-3",
        "streak-7",
    ]
