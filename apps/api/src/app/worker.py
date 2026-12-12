"""Arq worker: server-side practice checking via the sandbox.

Run with: ``arq app.worker.WorkerSettings``
"""

from typing import Any
from uuid import UUID

from arq.connections import RedisSettings
from sqlalchemy import select

from app.application.checker import (
    PyodideTest,
    build_pyodide_snippet,
    parse_pyodide_output,
    parse_pyodide_tests,
)
from app.application.ports.sandbox import SandboxPort
from app.core.config import settings
from app.infrastructure.db.models import PracticeTask
from app.infrastructure.db.session import SessionFactory
from app.infrastructure.sandbox import SubprocessSandbox


async def evaluate_practice_submission(
    code: str,
    tests: tuple[PyodideTest, ...],
    sandbox: SandboxPort,
) -> dict[str, Any]:
    result = await sandbox.execute_python(build_pyodide_snippet(code, tests), timeout_seconds=10.0)
    if result.timed_out or result.error:
        return {
            "passed": False,
            "results": {test.name: False for test in tests},
            "error": result.error,
            "timed_out": result.timed_out,
        }
    outcomes = parse_pyodide_output(result.stdout, tests)
    return {
        "passed": len(tests) > 0 and all(outcomes.values()),
        "results": outcomes,
        "error": None,
        "timed_out": False,
    }


async def check_practice_submission(
    ctx: dict[str, Any], user_id: str, task_id: str, code: str
) -> dict[str, Any]:
    async with SessionFactory() as session:
        task = await session.scalar(select(PracticeTask).where(PracticeTask.id == UUID(task_id)))
        if task is None:
            return {
                "task_id": task_id,
                "passed": False,
                "results": {},
                "error": "task not found",
                "timed_out": False,
            }
        tests = parse_pyodide_tests(task.tests)
    outcome = await evaluate_practice_submission(code, tests, SubprocessSandbox())
    return {"task_id": task_id, **outcome}


class WorkerSettings:
    functions = [check_practice_submission]
    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    max_jobs = 4
    job_timeout = 30
