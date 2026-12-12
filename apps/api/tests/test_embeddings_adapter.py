import json

import httpx
import pytest

from app.domain.exceptions.llm import LlmUnavailableError
from app.infrastructure.embeddings import OpenAIEmbeddings


def _adapter(handler, delays: list[float] | None = None) -> OpenAIEmbeddings:
    async def fake_sleep(seconds: float) -> None:
        if delays is not None:
            delays.append(seconds)

    return OpenAIEmbeddings(
        api_key="test-key",
        base_url="https://llm.example.com/v1",
        model="text-embedding-3-small",
        dimensions=3,
        timeout_seconds=5.0,
        max_retries=2,
        transport=httpx.MockTransport(handler),
        sleep=fake_sleep,
    )


@pytest.mark.asyncio
async def test_embed_parses_and_sorts_by_index() -> None:
    seen: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["body"] = json.loads(request.content)
        seen["auth"] = request.headers.get("Authorization")
        return httpx.Response(
            200,
            json={
                "data": [
                    {"index": 1, "embedding": [0.0, 1.0, 0.0]},
                    {"index": 0, "embedding": [1.0, 0.0, 0.0]},
                ]
            },
        )

    vectors = await _adapter(handler).embed(["bir", "ikki"])

    assert vectors == [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]]
    assert seen["auth"] == "Bearer test-key"
    assert seen["body"]["input"] == ["bir", "ikki"]
    assert seen["body"]["dimensions"] == 3


@pytest.mark.asyncio
async def test_embed_retries_retryable_errors() -> None:
    delays: list[float] = []
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if calls == 1:
            return httpx.Response(429, json={"error": "slow down"})
        return httpx.Response(200, json={"data": [{"index": 0, "embedding": [1.0, 0.0, 0.0]}]})

    vectors = await _adapter(handler, delays).embed(["bir"])

    assert vectors == [[1.0, 0.0, 0.0]]
    assert calls == 2
    assert delays == [0.5]


@pytest.mark.asyncio
async def test_embed_rejects_wrong_dimensions() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"data": [{"index": 0, "embedding": [1.0, 0.0]}]})

    with pytest.raises(LlmUnavailableError, match="Malformed"):
        await _adapter(handler).embed(["bir"])


@pytest.mark.asyncio
async def test_embed_empty_input_skips_provider() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError("provider must not be called")

    assert await _adapter(handler).embed([]) == []
