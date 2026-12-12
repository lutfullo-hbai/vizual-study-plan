from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base
from app.infrastructure.db.catalog_relations import (
    LessonPrerequisite,
    ModuleTranslation,
    TrackTranslation,
)
from app.infrastructure.db.content_import_model import ContentImport
from app.infrastructure.db.labs_models import Lab, LabStep, LabSubmission
from app.infrastructure.db.learning_models import (
    Achievement,
    LessonProgress,
    PracticeTask,
    Question,
    QuestionOption,
    Quiz,
    QuizAttempt,
    ReviewCard,
    Streak,
    UserAchievement,
)
from app.infrastructure.db.model_utils import TimestampMixin, uuid_pk
from app.infrastructure.db.rag_models import ContentEmbedding
from app.infrastructure.db.tutor_models import TutorConversation, TutorMessage

__all__ = [
    "Achievement",
    "ContentEmbedding",
    "ContentImport",
    "Enrollment",
    "GlossaryTerm",
    "Lab",
    "LabStep",
    "LabSubmission",
    "Lesson",
    "LessonProgress",
    "LessonPrerequisite",
    "LessonTranslation",
    "Module",
    "ModuleTranslation",
    "PracticeTask",
    "ProgressEvent",
    "Question",
    "QuestionOption",
    "Quiz",
    "QuizAttempt",
    "QuizChoice",
    "QuizQuestion",
    "RefreshToken",
    "ReviewCard",
    "Scene",
    "Streak",
    "Track",
    "TrackTranslation",
    "TutorConversation",
    "TutorMessage",
    "User",
    "UserAchievement",
    "uuid_pk",
]


class User(TimestampMixin, Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    email: Mapped[str] = mapped_column(String(320), unique=True, nullable=False)
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    display_name: Mapped[str] = mapped_column(String(120), nullable=False)
    locale: Mapped[str] = mapped_column(String(8), nullable=False, default="uz")
    role: Mapped[str] = mapped_column(String(32), nullable=False, default="learner")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    daily_goal_lessons: Mapped[int] = mapped_column(
        Integer, nullable=False, default=1, server_default=text("1")
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        CheckConstraint("role in ('learner','author','admin')", name="ck_users_role"),
        CheckConstraint("daily_goal_lessons > 0", name="ck_users_daily_goal_lessons_positive"),
    )


class Track(TimestampMixin, Base):
    __tablename__ = "tracks"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    slug: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    icon: Mapped[str | None] = mapped_column(String(64), nullable=True)
    order_no: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_published: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, default="draft", server_default=text("'draft'")
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (CheckConstraint("status in ('draft','published')", name="ck_tracks_status"),)


class Module(TimestampMixin, Base):
    __tablename__ = "modules"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    track_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tracks.id", ondelete="CASCADE"), nullable=False
    )
    slug: Mapped[str] = mapped_column(String(120), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    order_no: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    estimated_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    level: Mapped[str | None] = mapped_column(String(32), nullable=True)
    is_published: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, default="draft", server_default=text("'draft'")
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        UniqueConstraint("track_id", "slug", name="uq_modules_track_slug"),
        CheckConstraint(
            "estimated_minutes is null or estimated_minutes > 0",
            name="ck_modules_minutes_positive",
        ),
        CheckConstraint(
            "level is null or level in ('beginner','intermediate','advanced')",
            name="ck_modules_level",
        ),
        CheckConstraint("status in ('draft','published')", name="ck_modules_status"),
        Index("ix_modules_track_id", "track_id"),
    )


class Lesson(TimestampMixin, Base):
    __tablename__ = "lessons"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    module_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("modules.id", ondelete="CASCADE"), nullable=False
    )
    slug: Mapped[str] = mapped_column(String(120), nullable=False)
    order_no: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    estimated_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=10)
    content_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    content_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    scene_key: Mapped[str | None] = mapped_column(String(120), nullable=True)
    version: Mapped[int] = mapped_column(
        Integer, nullable=False, default=1, server_default=text("1")
    )
    is_published: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, default="draft", server_default=text("'draft'")
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        UniqueConstraint("module_id", "slug", name="uq_lessons_module_slug"),
        CheckConstraint("estimated_minutes > 0", name="ck_lessons_minutes_positive"),
        CheckConstraint("version > 0", name="ck_lessons_version_positive"),
        CheckConstraint("status in ('draft','published')", name="ck_lessons_status"),
        Index("ix_lessons_module_id", "module_id"),
    )


class LessonTranslation(TimestampMixin, Base):
    __tablename__ = "lesson_translations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    lesson_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("lessons.id", ondelete="CASCADE"), nullable=False
    )
    locale: Mapped[str] = mapped_column(String(8), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False, default="")
    body_mdx: Mapped[str] = mapped_column(Text, nullable=False, default="")

    __table_args__ = (
        UniqueConstraint("lesson_id", "locale", name="uq_lesson_translations_lesson_locale"),
        CheckConstraint("locale in ('uz','ru','en')", name="ck_lesson_translations_locale"),
        Index("ix_lesson_translations_lesson_id", "lesson_id"),
    )


class Scene(TimestampMixin, Base):
    __tablename__ = "scenes"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    lesson_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("lessons.id", ondelete="CASCADE"), nullable=False
    )
    order_no: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    scene_type: Mapped[str] = mapped_column(String(64), nullable=False)
    config: Mapped[dict[str, object]] = mapped_column(JSONB, nullable=False, default=dict)

    __table_args__ = (
        Index("ix_scenes_lesson_id", "lesson_id"),
        CheckConstraint("scene_type <> ''", name="ck_scenes_type_not_empty"),
    )


class QuizQuestion(TimestampMixin, Base):
    __tablename__ = "quiz_questions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    lesson_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("lessons.id", ondelete="CASCADE"), nullable=False
    )
    order_no: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    kind: Mapped[str] = mapped_column(String(32), nullable=False, default="single_choice")
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False, default="")

    __table_args__ = (
        Index("ix_quiz_questions_lesson_id", "lesson_id"),
        CheckConstraint(
            "kind in ('single_choice','multiple_choice','true_false','short_text')",
            name="ck_quiz_questions_kind",
        ),
    )


class QuizChoice(TimestampMixin, Base):
    __tablename__ = "quiz_choices"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    question_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("quiz_questions.id", ondelete="CASCADE"), nullable=False
    )
    order_no: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    label: Mapped[str] = mapped_column(Text, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    __table_args__ = (Index("ix_quiz_choices_question_id", "question_id"),)


class GlossaryTerm(TimestampMixin, Base):
    __tablename__ = "glossary_terms"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    slug: Mapped[str] = mapped_column(String(120), nullable=False)
    locale: Mapped[str] = mapped_column(String(8), nullable=False)
    term: Mapped[str] = mapped_column(String(200), nullable=False)
    short_definition: Mapped[str] = mapped_column(Text, nullable=False)
    long_definition: Mapped[str] = mapped_column(Text, nullable=False, default="")

    __table_args__ = (
        UniqueConstraint("slug", "locale", name="uq_glossary_terms_slug_locale"),
        CheckConstraint("locale in ('uz','ru','en')", name="ck_glossary_terms_locale"),
    )


class Enrollment(TimestampMixin, Base):
    __tablename__ = "enrollments"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    track_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tracks.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="active")

    __table_args__ = (
        UniqueConstraint("user_id", "track_id", name="uq_enrollments_user_track"),
        CheckConstraint("status in ('active','completed','paused')", name="ck_enrollments_status"),
        Index("ix_enrollments_user_id", "user_id"),
        Index("ix_enrollments_track_id", "track_id"),
    )


class ProgressEvent(TimestampMixin, Base):
    __tablename__ = "progress_events"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    lesson_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("lessons.id", ondelete="CASCADE"), nullable=False
    )
    event_type: Mapped[str] = mapped_column(String(64), nullable=False)
    payload: Mapped[dict[str, object]] = mapped_column(
        JSONB, nullable=False, server_default=text("'{}'::jsonb")
    )

    __table_args__ = (
        Index("ix_progress_events_user_id", "user_id"),
        Index("ix_progress_events_lesson_id", "lesson_id"),
        CheckConstraint("event_type <> ''", name="ck_progress_events_type_not_empty"),
    )


class RefreshToken(TimestampMixin, Base):
    __tablename__ = "refresh_tokens"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    token_hash: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (Index("ix_refresh_tokens_user_id", "user_id"),)
