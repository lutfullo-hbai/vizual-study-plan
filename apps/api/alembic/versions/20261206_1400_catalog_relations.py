"""add catalog translations and lesson prerequisites

Revision ID: 20261206_0005
Revises: 20261206_0004
Create Date: 2026-12-06 14:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "20261206_0005"
down_revision: str | Sequence[str] | None = "20261206_0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    _create_translation_tables()
    _create_prerequisites()


def _timestamp_columns() -> list[sa.Column[object]]:
    return [
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    ]


def _create_translation_tables() -> None:
    _create_translation_table(
        "track_translations",
        "track_id",
        "tracks",
        "uq_track_translations_track_locale",
        "ck_track_translations_locale",
        "ix_track_translations_track_id",
    )
    _create_translation_table(
        "module_translations",
        "module_id",
        "modules",
        "uq_module_translations_module_locale",
        "ck_module_translations_locale",
        "ix_module_translations_module_id",
    )


def _create_translation_table(
    table_name: str,
    entity_column: str,
    entity_table: str,
    unique_name: str,
    locale_name: str,
    index_name: str,
) -> None:
    op.create_table(
        table_name,
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(entity_column, postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("locale", sa.String(length=8), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("summary", sa.Text(), server_default=sa.text("''"), nullable=False),
        *_timestamp_columns(),
        sa.CheckConstraint("locale in ('uz','ru','en')", name=locale_name),
        sa.ForeignKeyConstraint([entity_column], [f"{entity_table}.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(entity_column, "locale", name=unique_name),
    )
    op.create_index(index_name, table_name, [entity_column], unique=False)


def _create_prerequisites() -> None:
    op.create_table(
        "lesson_prerequisites",
        sa.Column("lesson_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("requires_lesson_id", postgresql.UUID(as_uuid=True), nullable=False),
        *_timestamp_columns(),
        sa.CheckConstraint(
            "lesson_id <> requires_lesson_id", name="ck_lesson_prerequisites_not_self"
        ),
        sa.ForeignKeyConstraint(["lesson_id"], ["lessons.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["requires_lesson_id"], ["lessons.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("lesson_id", "requires_lesson_id", name="pk_lesson_prerequisites"),
    )
    op.create_index("ix_lesson_prerequisites_lesson_id", "lesson_prerequisites", ["lesson_id"])
    op.create_index(
        "ix_lesson_prerequisites_requires_lesson_id",
        "lesson_prerequisites",
        ["requires_lesson_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_lesson_prerequisites_requires_lesson_id", table_name="lesson_prerequisites")
    op.drop_index("ix_lesson_prerequisites_lesson_id", table_name="lesson_prerequisites")
    op.drop_table("lesson_prerequisites")
    _drop_translation_table("module_translations", "ix_module_translations_module_id")
    _drop_translation_table("track_translations", "ix_track_translations_track_id")


def _drop_translation_table(table_name: str, index_name: str) -> None:
    op.drop_index(index_name, table_name=table_name)
    op.drop_table(table_name)
