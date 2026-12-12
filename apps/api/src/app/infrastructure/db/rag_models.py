import uuid

from pgvector.sqlalchemy import Vector
from sqlalchemy import CheckConstraint, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base
from app.infrastructure.db.model_utils import TimestampMixin, uuid_pk

EMBEDDING_DIMENSIONS = 1536


class ContentEmbedding(TimestampMixin, Base):
    __tablename__ = "content_embeddings"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    lesson_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("lessons.id", ondelete="CASCADE"), nullable=False
    )
    locale: Mapped[str] = mapped_column(String(8), nullable=False)
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    embedding: Mapped[list[float]] = mapped_column(Vector(EMBEDDING_DIMENSIONS), nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "lesson_id", "locale", "chunk_index", name="uq_content_embeddings_lesson_locale_chunk"
        ),
        CheckConstraint("locale in ('uz','ru','en')", name="ck_content_embeddings_locale"),
        CheckConstraint("chunk_index >= 0", name="ck_content_embeddings_chunk_non_negative"),
        CheckConstraint("length(content) > 0", name="ck_content_embeddings_content_not_empty"),
        Index("ix_content_embeddings_lesson_id", "lesson_id"),
        Index(
            "ix_content_embeddings_embedding_hnsw",
            "embedding",
            postgresql_using="hnsw",
            postgresql_ops={"embedding": "vector_cosine_ops"},
        ),
    )
