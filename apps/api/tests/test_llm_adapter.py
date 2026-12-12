import json

import httpx
import pytest

from app.application.ports.llm import LlmMessage
from app.domain.exceptions.llm import LlmTimeoutError, LlmUnavailableError
from app.infrastructure.llm import FakeLlmAdapter, OpenAICompatibleAdapter

MESSAGES = [
    LlmMessage(role="system", content="SEN: o'qituvchi"),
    LlmMessage(role="user", content="Salom"),
]


def _ok_response(text: str = "Salom!") -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "model": "gpt-4o-mini",
            "choices": [{"message": {"role": "assistant", "content": text}}],
            "usage": {"prompt_tokens": 11, "completion_tokens": 7, "total_tokens": 18},
        },
    )


def _adapter(
    handler, delays: list[float] | None = None, max_retries: int = 2
) -> OpenAICompatibleAdapter:
    async def fake_sleep(seconds: float) -> None:
        if delays is not None:
            delays.append(seconds)

    return OpenAICompatibleAdapter(
        api_key="test-key",
        base_url="https://llm.example.com/v1",
        model="gpt-4o-mini",
        timeout_seconds=5.0,
        max_retries=max_retries,
        transport=httpx.MockTransport(handler),
        sleep=fake_sleep,
    )


@pytest.mark.asyncio
async def test_complete_parses_text_usage_and_sends_auth() -> None:
    seen: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["auth"] = request.headers.get("Authorization")
        seen["body"] = json.loads(request.content)
        return _ok_response()

    result = await _adapter(handler).complete(MESSAGES)

    assert result.text == "Salom!"
    assert result.prompt_tokens == 11
    assert result.total_tokens == 18
    assert result.model == "gpt-4o-mini"
    assert result.latency_ms >= 0
    assert seen["url"] == "https://llm.example.com/v1/chat/completions"
    assert seen["auth"] == "Bearer test-key"
    assert seen["body"]["messages"][1]["content"] == "Salom"


@pytest.mark.asyncio
async def test_retries_retryable_status_then_succeeds() -> None:
    delays: list[float] = []
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if calls == 1:
            return httpx.Response(503, json={"error": "busy"})
        return _ok_response("Yaxshi")

    result = await _adapter(handler, delays).complete(MESSAGES)

    assert result.text == "Yaxshi"
    assert calls == 2
    assert delays == [0.5]


@pytest.mark.asyncio
async def test_non_retryable_status_fails_fast() -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(401, json={"error": "bad key"})

    with pytest.raises(LlmUnavailableError) as raised:
        await _adapter(handler).complete(MESSAGES)

    assert raised.value.status_code == 401
    assert calls == 1


@pytest.mark.asyncio
async def test_timeout_exhausts_retries() -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        raise httpx.TimeoutException("slow")

    with pytest.raises(LlmTimeoutError):
        await _adapter(handler, max_retries=1).complete(MESSAGES)

    assert calls == 2


@pytest.mark.asyncio
async def test_fake_adapter_is_deterministic() -> None:
    result = await FakeLlmAdapter().complete(MESSAGES)

    assert result.model == "fake-llm"
    assert "Salom" in result.text
    assert result.total_tokens == result.prompt_tokens + result.completion_tokens
