"""extend catalog schema for content pipeline

Revision ID: 20261206_0004
Revises: 20261206_0003
Create Date: 2026-12-06 13:10:00
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "20261206_0004"
down_revision: str | Sequence[str] | None = "20261206_0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    _extend_tracks()
    _extend_modules()
    _extend_lessons()


def _extend_tracks() -> None:
    op.add_column("tracks", sa.Column("icon", sa.String(length=64), nullable=True))
    op.add_column(
        "tracks",
        sa.Column(
            "status", sa.String(length=16), server_default=sa.text("'draft'"), nullable=False
        ),
    )
    op.execute("UPDATE tracks SET status = 'published' WHERE is_published")
    op.create_check_constraint("ck_tracks_status", "tracks", "status in ('draft','published')")


def _extend_modules() -> None:
    op.add_column(
        "modules",
        sa.Column("estimated_minutes", sa.Integer(), nullable=True),
    )
    op.add_column("modules", sa.Column("level", sa.String(length=32), nullable=True))
    op.add_column(
        "modules",
        sa.Column(
            "status", sa.String(length=16), server_default=sa.text("'draft'"), nullable=False
        ),
    )
    op.execute("UPDATE modules SET status = 'published' WHERE is_published")
    op.create_check_constraint(
        "ck_modules_minutes_positive",
        "modules",
        "estimated_minutes is null or estimated_minutes > 0",
    )
    op.create_check_constraint(
        "ck_modules_level",
        "modules",
        "level is null or level in ('beginner','intermediate','advanced')",
    )
    op.create_check_constraint("ck_modules_status", "modules", "status in ('draft','published')")


def _extend_lessons() -> None:
    op.add_column("lessons", sa.Column("content_path", sa.Text(), nullable=True))
    op.add_column("lessons", sa.Column("content_hash", sa.String(length=64), nullable=True))
    op.add_column("lessons", sa.Column("scene_key", sa.String(length=120), nullable=True))
    op.add_column(
        "lessons",
        sa.Column("version", sa.Integer(), server_default=sa.text("1"), nullable=False),
    )
    op.add_column(
        "lessons",
        sa.Column(
            "status", sa.String(length=16), server_default=sa.text("'draft'"), nullable=False
        ),
    )
    op.execute("UPDATE lessons SET status = 'published' WHERE is_published")
    op.create_check_constraint("ck_lessons_version_positive", "lessons", "version > 0")
    op.create_check_constraint("ck_lessons_status", "lessons", "status in ('draft','published')")


def downgrade() -> None:
    op.drop_constraint("ck_lessons_status", "lessons", type_="check")
    op.drop_constraint("ck_lessons_version_positive", "lessons", type_="check")
    op.drop_column("lessons", "status")
    op.drop_column("lessons", "version")
    op.drop_column("lessons", "scene_key")
    op.drop_column("lessons", "content_hash")
    op.drop_column("lessons", "content_path")

    op.drop_constraint("ck_modules_status", "modules", type_="check")
    op.drop_constraint("ck_modules_level", "modules", type_="check")
    op.drop_constraint("ck_modules_minutes_positive", "modules", type_="check")
    op.drop_column("modules", "status")
    op.drop_column("modules", "level")
    op.drop_column("modules", "estimated_minutes")

    op.drop_constraint("ck_tracks_status", "tracks", type_="check")
    op.drop_column("tracks", "status")
    op.drop_column("tracks", "icon")
