"""create practice tasks

Revision ID: 20261206_0011
Revises: 20261206_0010
Create Date: 2026-12-10 16:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "20261206_0011"
down_revision: str | Sequence[str] | None = "20261206_0010"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "practice_tasks",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("lesson_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("kind", sa.String(length=32), nullable=False),
        sa.Column("starter_code", sa.Text(), nullable=False),
        sa.Column(
            "tests",
            postgresql.JSONB(),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint("kind in ('pyodide')", name="ck_practice_tasks_kind"),
        sa.CheckConstraint("length(starter_code) > 0", name="ck_practice_tasks_starter_not_empty"),
        sa.ForeignKeyConstraint(["lesson_id"], ["lessons.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("lesson_id", name="uq_practice_tasks_lesson_id"),
    )
    op.create_index("ix_practice_tasks_lesson_id", "practice_tasks", ["lesson_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_practice_tasks_lesson_id", table_name="practice_tasks")
    op.drop_table("practice_tasks")
