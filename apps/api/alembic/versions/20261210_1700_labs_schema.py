"""create labs, lab steps and lab submissions

Revision ID: 20261206_0012
Revises: 20261206_0011
Create Date: 2026-12-10 17:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "20261206_0012"
down_revision: str | Sequence[str] | None = "20261206_0011"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "labs",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("module_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("slug", sa.String(length=120), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("difficulty", sa.String(length=32), nullable=False),
        sa.Column("runner_kind", sa.String(length=32), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint(
            "slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'",
            name="ck_labs_slug_pattern",
        ),
        sa.CheckConstraint(
            "difficulty in ('beginner','intermediate','advanced')",
            name="ck_labs_difficulty",
        ),
        sa.CheckConstraint("runner_kind in ('pyodide','terminal')", name="ck_labs_runner_kind"),
        sa.ForeignKeyConstraint(["module_id"], ["modules.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("module_id", "slug", name="uq_labs_module_slug"),
    )
    op.create_index("ix_labs_module_id", "labs", ["module_id"], unique=False)

    op.create_table(
        "lab_steps",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("lab_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("order_no", sa.Integer(), nullable=False),
        sa.Column("instruction", sa.Text(), nullable=False),
        sa.Column(
            "checker",
            postgresql.JSONB(),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint("order_no >= 0", name="ck_lab_steps_order_non_negative"),
        sa.ForeignKeyConstraint(["lab_id"], ["labs.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("lab_id", "order_no", name="uq_lab_steps_lab_order"),
    )
    op.create_index("ix_lab_steps_lab_id", "lab_steps", ["lab_id"], unique=False)

    op.create_table(
        "lab_submissions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("lab_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("step_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column(
            "result",
            postgresql.JSONB(),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column("duration_ms", sa.Integer(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint("status in ('passed','failed')", name="ck_lab_submissions_status"),
        sa.CheckConstraint(
            "duration_ms is null or duration_ms >= 0",
            name="ck_lab_submissions_duration_non_negative",
        ),
        sa.ForeignKeyConstraint(["lab_id"], ["labs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["step_id"], ["lab_steps.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_lab_submissions_user_lab", "lab_submissions", ["user_id", "lab_id"], unique=False
    )
    op.create_index(
        "ix_lab_submissions_user_step", "lab_submissions", ["user_id", "step_id"], unique=False
    )


def downgrade() -> None:
    op.drop_index("ix_lab_submissions_user_step", table_name="lab_submissions")
    op.drop_index("ix_lab_submissions_user_lab", table_name="lab_submissions")
    op.drop_table("lab_submissions")
    op.drop_index("ix_lab_steps_lab_id", table_name="lab_steps")
    op.drop_table("lab_steps")
    op.drop_index("ix_labs_module_id", table_name="labs")
    op.drop_table("labs")
