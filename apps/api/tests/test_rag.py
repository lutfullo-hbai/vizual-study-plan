import math
from uuid import uuid4

import pytest

from app.application.dto.rag import ContentChunk
from app.application.use_cases.chunking import chunk_text
from app.application.use_cases.indexing import IndexLessonContent, SearchContent
from app.infrastructure.embeddings import FakeEmbeddings


def _cosine(left: list[float], right: list[float]) -> float:
    return sum(a * b for a, b in zip(left, right, strict=True))


def test_chunk_text_keeps_short_text_as_one_chunk() -> None:
    assert chunk_text("Salom dunyo.") == ["Salom dunyo."]


def test_chunk_text_splits_long_text_with_overlap() -> None:
    paragraph = " ".join(f"soz{i}" for i in range(300))
    chunks = chunk_text(paragraph, max_chars=200, overlap_chars=20)

    assert len(chunks) > 1
    assert all(len(chunk) <= 200 for chunk in chunks)
    assert chunks[0].startswith("soz0")
    # overlap: second chunk starts inside the tail of the first chunk's words
    tail_words = chunks[0].split()[-2:]
    assert any(word in chunks[1] for word in tail_words)


def test_chunk_text_empty_returns_empty() -> None:
    assert chunk_text("  \n\n ") == []


@pytest.mark.asyncio
async def test_fake_embeddings_are_deterministic_and_normalized() -> None:
    embeddings = FakeEmbeddings(dimensions=64)

    [first] = await embeddings.embed(["o'zgaruvchi qiymat"])
    [second] = await embeddings.embed(["o'zgaruvchi qiymat"])

    assert first == second
    assert len(first) == 64
    assert math.sqrt(sum(value * value for value in first)) == pytest.approx(1.0)


@pytest.mark.asyncio
async def test_fake_embeddings_rank_similar_text_closer() -> None:
    embeddings = FakeEmbeddings(dimensions=256)
    query, similar, unrelated = await embeddings.embed(
        [
            "o'zgaruvchi qiymat saqlaydi",
            "o'zgaruvchi qiymat saqlovchi quti",
            "pishiriq retsepti non",
        ]
    )

    assert _cosine(query, similar) > _cosine(query, unrelated)


class _FakeIndexRepository:
    def __init__(self) -> None:
        self.replaced: tuple[object, str, list[ContentChunk]] | None = None
        self.search_args: tuple[list[float], str, int] | None = None

    async def replace_lesson_chunks(
        self, lesson_id, locale: str, chunks: list[ContentChunk]
    ) -> None:
        self.replaced = (lesson_id, locale, chunks)

    async def search(
        self, query_embedding: list[float], *, locale: str, limit: int = 5
    ) -> list[ContentChunk]:
        self.search_args = (query_embedding, locale, limit)
        return [
            ContentChunk(
                lesson_id="lesson-1",
                locale=locale,
                chunk_index=0,
                content="top chunk",
            )
        ]


@pytest.mark.asyncio
async def test_index_lesson_content_chunks_embeds_and_replaces() -> None:
    repository = _FakeIndexRepository()
    lesson_id = uuid4()

    count = await IndexLessonContent(repository, FakeEmbeddings(dimensions=32)).execute(
        lesson_id,
        "uz",
        "O'zgaruvchi",
        "Qiymat saqlaydigan nomli quti. " * 40,
    )

    assert repository.replaced is not None
    replaced_id, locale, chunks = repository.replaced
    assert replaced_id == lesson_id
    assert locale == "uz"
    assert count == len(chunks) >= 1
    assert [chunk.chunk_index for chunk in chunks] == list(range(len(chunks)))
    assert all(len(chunk.embedding) == 32 for chunk in chunks)
    assert chunks[0].content.startswith("O'zgaruvchi")


@pytest.mark.asyncio
async def test_search_content_embeds_query_and_delegates() -> None:
    repository = _FakeIndexRepository()
    embeddings = FakeEmbeddings(dimensions=16)

    results = await SearchContent(repository, embeddings).execute(
        "qiymat saqlaydi", locale="ru", limit=3
    )

    assert results[0].content == "top chunk"
    assert repository.search_args is not None
    vector, locale, limit = repository.search_args
    assert locale == "ru"
    assert limit == 3
    [expected] = await embeddings.embed(["qiymat saqlaydi"])
    assert vector == expected
