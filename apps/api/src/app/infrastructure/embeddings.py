"""Hashed bag-of-words embeddings: deterministic, dependency-free stand-in.

Vectors live in the same 1536 dimensions as the production embedding model
so local indexing/search works end-to-end without a provider key. Semantic
quality is intentionally minimal (lexical overlap only).
"""

import asyncio
import hashlib
import math
import re
from collections.abc import Awaitable, Callable

import httpx

from app.application.ports.embedding import EmbeddingPort
from app.core.config import Settings
from app.domain.exceptions.llm import LlmTimeoutError, LlmUnavailableError
from app.infrastructure.db.rag_models import EMBEDDING_DIMENSIONS

_TOKEN_PATTERN = re.compile(r"[^\W_]+", re.UNICODE)

DEFAULT_DIMENSIONS = 1536


class FakeEmbeddings:
    def __init__(self, dimensions: int = DEFAULT_DIMENSIONS) -> None:
        self._dimensions = dimensions

    def _embed_one(self, text: str) -> list[float]:
        vector = [0.0] * self._dimensions
        for token in _TOKEN_PATTERN.findall(text.lower()):
            digest = int.from_bytes(hashlib.md5(token.encode()).digest()[:8], "big")
            index = digest % self._dimensions
            sign = 1.0 if (digest >> 63) & 1 else -1.0
            vector[index] += sign
        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector
        return [value / norm for value in vector]

    async def embed(self, texts: list[str]) -> list[list[float]]:
        return [self._embed_one(text) for text in texts]


_RETRYABLE_STATUS_CODES = {408, 429, 500, 502, 503, 504}
_INITIAL_BACKOFF_SECONDS = 0.5


class OpenAIEmbeddings:
    """OpenAI-compatible embeddings adapter (same provider config as chat)."""

    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        model: str,
        dimensions: int = EMBEDDING_DIMENSIONS,
        timeout_seconds: float = 30.0,
        max_retries: int = 2,
        transport: httpx.AsyncBaseTransport | None = None,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._dimensions = dimensions
        self._timeout_seconds = timeout_seconds
        self._max_retries = max_retries
        self._transport = transport
        self._sleep = sleep

    async def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        payload = {"model": self._model, "input": texts, "dimensions": self._dimensions}
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }
        last_error: Exception | None = None
        for attempt in range(self._max_retries + 1):
            if attempt > 0:
                await self._sleep(_INITIAL_BACKOFF_SECONDS * (2 ** (attempt - 1)))
            try:
                async with httpx.AsyncClient(
                    base_url=self._base_url,
                    timeout=self._timeout_seconds,
                    transport=self._transport,
                ) as client:
                    response = await client.post("/embeddings", json=payload, headers=headers)
            except httpx.TimeoutException as error:
                last_error = error
                continue
            except httpx.HTTPError as error:
                last_error = error
                continue

            if response.status_code in _RETRYABLE_STATUS_CODES and attempt < self._max_retries:
                last_error = LlmUnavailableError(
                    f"Embedding provider returned {response.status_code}",
                    status_code=response.status_code,
                )
                continue
            if response.status_code >= 400:
                raise LlmUnavailableError(
                    f"Embedding provider returned {response.status_code}",
                    status_code=response.status_code,
                )
            return self._parse(response)
        if isinstance(last_error, httpx.TimeoutException):
            raise LlmTimeoutError("Embedding request timed out") from last_error
        raise LlmUnavailableError(
            f"Embedding request failed: {last_error}" if last_error else "Embedding request failed"
        ) from last_error

    def _parse(self, response: httpx.Response) -> list[list[float]]:
        try:
            body = response.json()
            items = sorted(body["data"], key=lambda item: int(item["index"]))
            vectors = [[float(value) for value in item["embedding"]] for item in items]
        except (KeyError, IndexError, TypeError, ValueError) as error:
            raise LlmUnavailableError("Malformed embeddings response") from error
        if any(len(vector) != self._dimensions for vector in vectors):
            raise LlmUnavailableError("Malformed embeddings response")
        return vectors


def build_embedding_port(settings: Settings) -> EmbeddingPort:
    api_key = settings.llm_api_key.get_secret_value() if settings.llm_api_key else ""
    if not api_key:
        return FakeEmbeddings()
    return OpenAIEmbeddings(
        api_key=api_key,
        base_url=settings.llm_base_url,
        model=settings.llm_embedding_model,
        timeout_seconds=settings.llm_timeout_seconds,
        max_retries=settings.llm_max_retries,
    )
