from dataclasses import dataclass
from typing import Literal, Protocol


@dataclass(frozen=True)
class LlmMessage:
    role: Literal["system", "user", "assistant"]
    content: str


@dataclass(frozen=True)
class LlmCompletion:
    text: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    model: str
    latency_ms: float


class LlmPort(Protocol):
    async def complete(
        self, messages: list[LlmMessage], *, max_tokens: int = 800
    ) -> LlmCompletion: ...
