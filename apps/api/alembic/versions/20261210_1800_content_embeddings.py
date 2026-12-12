"""create content embeddings for RAG (pgvector)

Revision ID: 20261206_0013
Revises: 20261206_0012
Create Date: 2026-12-10 18:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from pgvector.sqlalchemy import Vector
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "20261206_0013"
down_revision: str | Sequence[str] | None = "20261206_0012"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.create_table(
        "content_embeddings",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("lesson_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("locale", sa.String(length=8), nullable=False),
        sa.Column("chunk_index", sa.Integer(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("embedding", Vector(1536), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint("locale in ('uz','ru','en')", name="ck_content_embeddings_locale"),
        sa.CheckConstraint("chunk_index >= 0", name="ck_content_embeddings_chunk_non_negative"),
        sa.CheckConstraint("length(content) > 0", name="ck_content_embeddings_content_not_empty"),
        sa.ForeignKeyConstraint(["lesson_id"], ["lessons.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "lesson_id", "locale", "chunk_index", name="uq_content_embeddings_lesson_locale_chunk"
        ),
    )
    op.create_index(
        "ix_content_embeddings_lesson_id", "content_embeddings", ["lesson_id"], unique=False
    )
    op.create_index(
        "ix_content_embeddings_embedding_hnsw",
        "content_embeddings",
        ["embedding"],
        unique=False,
        postgresql_using="hnsw",
        postgresql_ops={"embedding": "vector_cosine_ops"},
    )


def downgrade() -> None:
    op.drop_index("ix_content_embeddings_embedding_hnsw", table_name="content_embeddings")
    op.drop_index("ix_content_embeddings_lesson_id", table_name="content_embeddings")
    op.drop_table("content_embeddings")
