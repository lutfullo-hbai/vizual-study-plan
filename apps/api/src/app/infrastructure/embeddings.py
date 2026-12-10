"""Hashed bag-of-words embeddings: deterministic, dependency-free stand-in.

Vectors live in the same 1536 dimensions as the production embedding model
so local indexing/search works end-to-end without a provider key. Semantic
quality is intentionally minimal (lexical overlap only).
"""

import hashlib
import math
import re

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
