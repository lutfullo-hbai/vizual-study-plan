import pytest

from app.application.checker import PyodideTest
from app.infrastructure.sandbox import SubprocessSandbox
from app.worker import evaluate_practice_submission


@pytest.mark.asyncio
async def test_evaluate_practice_submission_passes_correct_code() -> None:
    outcome = await evaluate_practice_submission(
        "yosh = 12",
        (PyodideTest(name="yosh", code="assert yosh == 12"),),
        SubprocessSandbox(),
    )

    assert outcome["passed"] is True
    assert outcome["results"] == {"yosh": True}
    assert outcome["error"] is None


@pytest.mark.asyncio
async def test_evaluate_practice_submission_fails_wrong_code() -> None:
    outcome = await evaluate_practice_submission(
        "yosh = 1",
        (PyodideTest(name="yosh", code="assert yosh == 12"),),
        SubprocessSandbox(),
    )

    assert outcome["passed"] is False
    assert outcome["results"] == {"yosh": False}
