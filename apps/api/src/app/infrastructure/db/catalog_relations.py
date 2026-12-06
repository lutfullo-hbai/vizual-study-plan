from __future__ import annotations

import uuid

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base
from app.infrastructure.db.model_utils import TimestampMixin, uuid_pk


class TrackTranslation(TimestampMixin, Base):
    __tablename__ = "track_translations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    track_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tracks.id", ondelete="CASCADE"), nullable=False
    )
    locale: Mapped[str] = mapped_column(String(8), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False, default="")

    __table_args__ = (
        UniqueConstraint("track_id", "locale", name="uq_track_translations_track_locale"),
        CheckConstraint("locale in ('uz','ru','en')", name="ck_track_translations_locale"),
        Index("ix_track_translations_track_id", "track_id"),
    )


class ModuleTranslation(TimestampMixin, Base):
    __tablename__ = "module_translations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    module_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("modules.id", ondelete="CASCADE"), nullable=False
    )
    locale: Mapped[str] = mapped_column(String(8), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False, default="")

    __table_args__ = (
        UniqueConstraint("module_id", "locale", name="uq_module_translations_module_locale"),
        CheckConstraint("locale in ('uz','ru','en')", name="ck_module_translations_locale"),
        Index("ix_module_translations_module_id", "module_id"),
    )


class LessonPrerequisite(TimestampMixin, Base):
    __tablename__ = "lesson_prerequisites"

    lesson_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("lessons.id", ondelete="CASCADE"), primary_key=True
    )
    requires_lesson_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("lessons.id", ondelete="CASCADE"), primary_key=True
    )

    __table_args__ = (
        CheckConstraint("lesson_id <> requires_lesson_id", name="ck_lesson_prerequisites_not_self"),
        Index("ix_lesson_prerequisites_lesson_id", "lesson_id"),
        Index("ix_lesson_prerequisites_requires_lesson_id", "requires_lesson_id"),
    )
