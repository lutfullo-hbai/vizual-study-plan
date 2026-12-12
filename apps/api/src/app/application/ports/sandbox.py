from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class SandboxResult:
    stdout: str
    error: str | None = None
    timed_out: bool = False


class SandboxPort(Protocol):
    async def execute_python(self, code: str, *, timeout_seconds: float = 5.0) -> SandboxResult: ...
