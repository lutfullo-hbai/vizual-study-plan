"""create content import history

Revision ID: 20261206_0006
Revises: 20261206_0005
Create Date: 2026-12-06 15:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "20261206_0006"
down_revision: str | Sequence[str] | None = "20261206_0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "content_imports",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("requested_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("commit_sha", sa.String(64), nullable=False),
        sa.Column("idempotency_key", sa.String(128), nullable=False),
        sa.Column("status", sa.String(16), server_default=sa.text("'running'"), nullable=False),
        sa.Column("stats", postgresql.JSONB(), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint(
            "status in ('running','succeeded','failed')", name="ck_content_imports_status"
        ),
        sa.CheckConstraint(
            "length(commit_sha) in (40,64) and commit_sha !~ '[^0-9a-f]'",
            name="ck_content_imports_commit_sha",
        ),
        sa.ForeignKeyConstraint(["requested_by"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_content_imports_idempotency_key"),
    )
    op.create_index("ix_content_imports_requested_by", "content_imports", ["requested_by"])


def downgrade() -> None:
    op.drop_index("ix_content_imports_requested_by", table_name="content_imports")
    op.drop_table("content_imports")
