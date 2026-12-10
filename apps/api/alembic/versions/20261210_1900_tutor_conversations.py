"""create tutor conversations and messages

Revision ID: 20261206_0014
Revises: 20261206_0013
Create Date: 2026-12-10 19:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "20261206_0014"
down_revision: str | Sequence[str] | None = "20261206_0013"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "tutor_conversations",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("lesson_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.ForeignKeyConstraint(["lesson_id"], ["lessons.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_tutor_conversations_user_id", "tutor_conversations", ["user_id"], unique=False
    )
    op.create_index(
        "ix_tutor_conversations_lesson_id", "tutor_conversations", ["lesson_id"], unique=False
    )

    op.create_table(
        "tutor_messages",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("conversation_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("role", sa.String(length=16), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("tokens_used", sa.Integer(), nullable=False),
        sa.Column("prompt_version", sa.String(length=32), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint("role in ('system','user','assistant')", name="ck_tutor_messages_role"),
        sa.CheckConstraint("length(content) > 0", name="ck_tutor_messages_content_not_empty"),
        sa.CheckConstraint("tokens_used >= 0", name="ck_tutor_messages_tokens_non_negative"),
        sa.ForeignKeyConstraint(
            ["conversation_id"], ["tutor_conversations.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_tutor_messages_conversation_created",
        "tutor_messages",
        ["conversation_id", "created_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_tutor_messages_conversation_created", table_name="tutor_messages")
    op.drop_table("tutor_messages")
    op.drop_index("ix_tutor_conversations_lesson_id", table_name="tutor_conversations")
    op.drop_index("ix_tutor_conversations_user_id", table_name="tutor_conversations")
    op.drop_table("tutor_conversations")
