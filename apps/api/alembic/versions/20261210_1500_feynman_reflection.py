"""add feynman reflection text to lesson progress

Revision ID: 20261206_0010
Revises: 20261206_0009
Create Date: 2026-12-10 15:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "20261206_0010"
down_revision: str | Sequence[str] | None = "20261206_0009"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("lesson_progress", sa.Column("feynman_text", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("lesson_progress", "feynman_text")
