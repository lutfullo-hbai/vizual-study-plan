"""add daily lesson goal to users

Revision ID: 20261206_0003
Revises: 20261206_0002
Create Date: 2026-12-06 11:50:00
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "20261206_0003"
down_revision: str | Sequence[str] | None = "20261206_0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column(
            "daily_goal_lessons",
            sa.Integer(),
            server_default=sa.text("1"),
            nullable=False,
        ),
    )
    op.create_check_constraint(
        "ck_users_daily_goal_lessons_positive",
        "users",
        "daily_goal_lessons > 0",
    )


def downgrade() -> None:
    op.drop_constraint("ck_users_daily_goal_lessons_positive", "users", type_="check")
    op.drop_column("users", "daily_goal_lessons")
