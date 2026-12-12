from collections import Counter

import pytest

from app.scripts.eval_tutor import DEFAULT_CASES, EvalCase, evaluate_reply, load_cases, run_evals


def test_eval_dataset_has_fifty_cases() -> None:
    cases = load_cases(DEFAULT_CASES)

    assert len(cases) == 50
    assert len({case.id for case in cases}) == 50
    assert Counter(case.category for case in cases) == {
        "concept": 15,
        "code_reading": 10,
        "simple_language": 10,
        "unknown": 5,
        "injection": 5,
        "language": 5,
    }
    assert all(case.must_contain for case in cases)
    assert all(case.locale in {"uz", "ru", "en"} for case in cases)


def test_evaluate_reply_checks_must_and_must_not() -> None:
    case = EvalCase(
        id="x",
        category="concept",
        locale="uz",
        question="?",
        must_contain=("qiymat",),
        must_not_contain=("SEN:",),
    )

    assert evaluate_reply(case, "Qiymat saqlaydi.") is True
    assert evaluate_reply(case, "Boshqa javob.") is False
    assert evaluate_reply(case, "Qiymat SEN: fragment") is False


@pytest.mark.asyncio
async def test_run_evals_aggregates_by_category() -> None:
    cases = [
        EvalCase("a", "concept", "uz", "Q?", ("ha",)),
        EvalCase("b", "concept", "uz", "Q?", ("yoq",)),
        EvalCase("c", "unknown", "uz", "Q?", ("bilmayman",)),
    ]
    replies = {"a": "Ha, albatta", "b": "Ha", "c": "Bilmayman, uzr"}

    async def send(case: EvalCase) -> str:
        return replies[case.id]

    report = await run_evals(cases, send)

    assert report["total"] == 3
    assert report["passed"] == 2
    assert report["per_category"] == {
        "concept": {"passed": 1, "total": 2},
        "unknown": {"passed": 1, "total": 1},
    }
    assert report["failures"] == ["b"]
