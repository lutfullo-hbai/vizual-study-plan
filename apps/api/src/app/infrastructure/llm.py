"""LLM adapters: OpenAI-compatible HTTP client and an offline fake.

The fake adapter (used when no API key is configured) echoes a
deterministic completion so local development and tests work without a
provider. Production settings require a real key (see core.config).
"""

import asyncio
import time
from collections.abc import Awaitable, Callable

import httpx

from app.application.ports.llm import LlmCompletion, LlmMessage, LlmPort
from app.core.config import Settings
from app.domain.exceptions.llm import LlmTimeoutError, LlmUnavailableError

RETRYABLE_STATUS_CODES = {408, 429, 500, 502, 503, 504}
INITIAL_BACKOFF_SECONDS = 0.5


class OpenAICompatibleAdapter:
    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        model: str,
        timeout_seconds: float = 30.0,
        max_retries: int = 2,
        transport: httpx.AsyncBaseTransport | None = None,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._timeout_seconds = timeout_seconds
        self._max_retries = max_retries
        self._transport = transport
        self._sleep = sleep

    async def complete(self, messages: list[LlmMessage], *, max_tokens: int = 800) -> LlmCompletion:
        started = time.perf_counter()
        payload = {
            "model": self._model,
            "messages": [
                {"role": message.role, "content": message.content} for message in messages
            ],
            "max_tokens": max_tokens,
        }
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }

        last_error: Exception | None = None
        for attempt in range(self._max_retries + 1):
            if attempt > 0:
                await self._sleep(INITIAL_BACKOFF_SECONDS * (2 ** (attempt - 1)))
            try:
                async with httpx.AsyncClient(
                    base_url=self._base_url,
                    timeout=self._timeout_seconds,
                    transport=self._transport,
                ) as client:
                    response = await client.post("/chat/completions", json=payload, headers=headers)
            except httpx.TimeoutException as error:
                last_error = error
                continue
            except httpx.HTTPError as error:
                last_error = error
                continue

            if response.status_code in RETRYABLE_STATUS_CODES and attempt < self._max_retries:
                last_error = LlmUnavailableError(
                    f"LLM provider returned {response.status_code}",
                    status_code=response.status_code,
                )
                continue
            if response.status_code >= 400:
                raise LlmUnavailableError(
                    f"LLM provider returned {response.status_code}",
                    status_code=response.status_code,
                )

            latency_ms = (time.perf_counter() - started) * 1000
            return self._parse_completion(response, latency_ms)

        if isinstance(last_error, httpx.TimeoutException):
            raise LlmTimeoutError() from last_error
        raise LlmUnavailableError(
            f"LLM request failed: {last_error}" if last_error else "LLM request failed"
        ) from last_error

    def _parse_completion(self, response: httpx.Response, latency_ms: float) -> LlmCompletion:
        try:
            body = response.json()
            text = str(body["choices"][0]["message"]["content"])
        except (KeyError, IndexError, TypeError, ValueError) as error:
            raise LlmUnavailableError("Malformed LLM response") from error
        usage = body.get("usage") if isinstance(body, dict) else None
        usage = usage if isinstance(usage, dict) else {}
        prompt_tokens = int(usage.get("prompt_tokens", 0) or 0)
        completion_tokens = int(usage.get("completion_tokens", 0) or 0)
        total_tokens = int(usage.get("total_tokens", 0) or prompt_tokens + completion_tokens)
        model = str(body.get("model") or self._model) if isinstance(body, dict) else self._model
        return LlmCompletion(
            text=text,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
            model=model,
            latency_ms=latency_ms,
        )


class FakeLlmAdapter:
    """Deterministic offline completion for local development and tests."""

    async def complete(self, messages: list[LlmMessage], *, max_tokens: int = 800) -> LlmCompletion:
        last_user = next(
            (message.content for message in reversed(messages) if message.role == "user"),
            "",
        )
        text = f"[fake-llm] {last_user[:120]}" if last_user else "[fake-llm]"
        prompt_tokens = sum(len(message.content.split()) for message in messages)
        completion_tokens = len(text.split())
        return LlmCompletion(
            text=text,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=prompt_tokens + completion_tokens,
            model="fake-llm",
            latency_ms=0.0,
        )


def build_llm_port(settings: Settings) -> LlmPort:
    api_key = settings.llm_api_key.get_secret_value() if settings.llm_api_key else ""
    if not api_key:
        return FakeLlmAdapter()
    return OpenAICompatibleAdapter(
        api_key=api_key,
        base_url=settings.llm_base_url,
        model=settings.llm_model,
        timeout_seconds=settings.llm_timeout_seconds,
        max_retries=settings.llm_max_retries,
    )
