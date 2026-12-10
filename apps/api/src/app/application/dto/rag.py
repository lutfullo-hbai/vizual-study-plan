from dataclasses import dataclass, field


@dataclass(frozen=True)
class ContentChunk:
    lesson_id: str
    locale: str
    chunk_index: int
    content: str
    embedding: list[float] = field(default_factory=list)
