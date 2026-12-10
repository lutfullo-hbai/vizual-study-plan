"""Stage-1 server sandbox prototype: isolated Python subprocess execution.

Isolation here is process-level only (scrubbed environment, empty temp
working directory, CPU/memory/file-size rlimits, hard timeout with process
group kill). It is a prototype for the checker worker (M6-08) — network
isolation requires the container sandbox planned as the production step.
"""

import asyncio
import math
import os
import resource
import signal
import sys
import tempfile
from pathlib import Path

from app.application.ports.sandbox import SandboxResult

MAX_OUTPUT_BYTES = 64 * 1024
MEMORY_LIMIT_BYTES = 256 * 1024 * 1024
FILE_SIZE_LIMIT_BYTES = 1_000_000


def _apply_limits(cpu_seconds: int) -> None:
    resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds + 1))
    resource.setrlimit(resource.RLIMIT_AS, (MEMORY_LIMIT_BYTES, MEMORY_LIMIT_BYTES))
    resource.setrlimit(
        resource.RLIMIT_FSIZE,
        (FILE_SIZE_LIMIT_BYTES, FILE_SIZE_LIMIT_BYTES),
    )
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


class SubprocessSandbox:
    """Executes snippets in a fresh ``python3 -I`` subprocess per run."""

    async def execute_python(self, code: str, *, timeout_seconds: float = 5.0) -> SandboxResult:
        with tempfile.TemporaryDirectory(prefix="va-sandbox-") as temp_dir:
            script = Path(temp_dir) / "main.py"
            script.write_text(code, encoding="utf-8")
            env = {
                "PATH": os.environ.get("PATH", ""),
                "PYTHONNOUSERSITE": "1",
                "PYTHONDONTWRITEBYTECODE": "1",
            }
            cpu_seconds = max(1, math.ceil(timeout_seconds) + 1)
            process = await asyncio.create_subprocess_exec(
                sys.executable,
                "-I",
                str(script),
                cwd=temp_dir,
                env=env,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                preexec_fn=lambda: _apply_limits(cpu_seconds),
                start_new_session=True,
            )
            try:
                stdout_bytes, stderr_bytes = await asyncio.wait_for(
                    process.communicate(), timeout=timeout_seconds
                )
            except TimeoutError:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                await process.wait()
                return SandboxResult(stdout="", timed_out=True)

            stdout = stdout_bytes[:MAX_OUTPUT_BYTES].decode("utf-8", errors="replace")
            if process.returncode == 0:
                return SandboxResult(stdout=stdout)
            stderr = stderr_bytes[:MAX_OUTPUT_BYTES].decode("utf-8", errors="replace").strip()
            return SandboxResult(
                stdout=stdout,
                error=stderr or f"process exited with code {process.returncode}",
            )
