import os

import pytest

from app.application.checker import PyodideTest, build_pyodide_snippet, parse_pyodide_output
from app.infrastructure.sandbox import SubprocessSandbox


@pytest.mark.asyncio
async def test_sandbox_executes_printing_code() -> None:
    result = await SubprocessSandbox().execute_python("print(2 + 3)")

    assert result.stdout == "5\n"
    assert result.error is None
    assert result.timed_out is False


@pytest.mark.asyncio
async def test_sandbox_reports_code_errors() -> None:
    result = await SubprocessSandbox().execute_python("raise ValueError('boom')")

    assert result.error is not None
    assert "boom" in result.error
    assert result.timed_out is False


@pytest.mark.asyncio
async def test_sandbox_times_out_and_kills_infinite_loop() -> None:
    result = await SubprocessSandbox().execute_python("while True:\n    pass", timeout_seconds=0.5)

    assert result.timed_out is True


@pytest.mark.asyncio
async def test_sandbox_scrubs_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VA_SECRET_TOKEN", "super-secret")
    result = await SubprocessSandbox().execute_python(
        "import os; print(repr(os.environ.get('VA_SECRET_TOKEN')))"
    )

    assert "super-secret" not in result.stdout
    assert result.stdout.strip() == "None"


@pytest.mark.asyncio
async def test_sandbox_runs_checker_snippet() -> None:
    tests = (PyodideTest(name="yosh", code="assert yosh == 12"),)
    snippet = build_pyodide_snippet("yosh = 12", tests)

    result = await SubprocessSandbox().execute_python(snippet)

    assert result.error is None
    assert parse_pyodide_output(result.stdout, tests) == {"yosh": True}
    assert os.environ.get("PATH")
