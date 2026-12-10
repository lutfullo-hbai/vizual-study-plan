from datetime import UTC, datetime, timedelta

import pytest

from app.application.use_cases.sm2 import DEFAULT_EASE, ReviewState, apply_review

NOW = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)


def test_first_successful_review_schedules_tomorrow() -> None:
    outcome = apply_review(ReviewState(), 5, NOW)

    assert outcome.state.repetitions == 1
    assert outcome.state.interval_days == 1
    assert outcome.state.ease == pytest.approx(DEFAULT_EASE + 0.1)
    assert outcome.due_at == NOW + timedelta(days=1)


def test_second_success_schedules_six_days() -> None:
    state = ReviewState(ease=2.6, interval_days=1, repetitions=1)

    outcome = apply_review(state, 4, NOW)

    assert outcome.state.repetitions == 2
    assert outcome.state.interval_days == 6
    assert outcome.state.ease == pytest.approx(2.6)


def test_later_reviews_scale_interval_by_ease() -> None:
    state = ReviewState(ease=2.6, interval_days=6, repetitions=2)

    outcome = apply_review(state, 5, NOW)

    assert outcome.state.interval_days == round(6 * 2.7)
    assert outcome.due_at == NOW + timedelta(days=outcome.state.interval_days)


def test_failed_review_resets_repetitions() -> None:
    state = ReviewState(ease=2.5, interval_days=6, repetitions=3)

    outcome = apply_review(state, 0, NOW)

    assert outcome.state.repetitions == 0
    assert outcome.state.interval_days == 1
    assert outcome.state.ease < 2.5


def test_ease_is_clamped_at_minimum() -> None:
    state = ReviewState(ease=1.3, interval_days=1, repetitions=0)

    outcome = apply_review(state, 0, NOW)

    assert outcome.state.ease == 1.3


def test_invalid_quality_rejected() -> None:
    with pytest.raises(ValueError, match="quality"):
        apply_review(ReviewState(), 6, NOW)
