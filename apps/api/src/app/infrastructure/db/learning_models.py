import uuid
from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base
from app.infrastructure.db.model_utils import TimestampMixin, uuid_pk

QUESTION_TYPES = ("single", "multiple", "true_false", "short_text")
LESSON_PROGRESS_STATUSES = ("not_started", "in_progress", "completed")


class Quiz(TimestampMixin, Base):
    __tablename__ = "quizzes"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    lesson_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("lessons.id", ondelete="CASCADE"), nullable=False
    )
    pass_score: Mapped[int] = mapped_column(
        Integer, nullable=False, default=70, server_default=text("70")
    )

    __table_args__ = (
        UniqueConstraint("lesson_id", name="uq_quizzes_lesson_id"),
        CheckConstraint("pass_score between 0 and 100", name="ck_quizzes_pass_score_range"),
        Index("ix_quizzes_lesson_id", "lesson_id"),
    )


class Question(TimestampMixin, Base):
    __tablename__ = "questions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    quiz_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("quizzes.id", ondelete="CASCADE"), nullable=False
    )
    type: Mapped[str] = mapped_column(String(32), nullable=False, default="single")
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False, default="")
    payload: Mapped[dict[str, object]] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )
    order_no: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    __table_args__ = (
        UniqueConstraint("quiz_id", "order_no", name="uq_questions_quiz_order"),
        CheckConstraint(
            "type in ('single','multiple','true_false','short_text')",
            name="ck_questions_type",
        ),
        CheckConstraint("order_no >= 0", name="ck_questions_order_non_negative"),
        Index("ix_questions_quiz_id", "quiz_id"),
    )


class QuestionOption(TimestampMixin, Base):
    __tablename__ = "question_options"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    question_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("questions.id", ondelete="CASCADE"), nullable=False
    )
    text: Mapped[str] = mapped_column(Text, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    order_no: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    __table_args__ = (
        UniqueConstraint("question_id", "order_no", name="uq_question_options_question_order"),
        CheckConstraint("length(text) > 0", name="ck_question_options_text_not_empty"),
        CheckConstraint("order_no >= 0", name="ck_question_options_order_non_negative"),
        Index("ix_question_options_question_id", "question_id"),
    )


class QuizAttempt(TimestampMixin, Base):
    __tablename__ = "quiz_attempts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    quiz_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("quizzes.id", ondelete="CASCADE"), nullable=False
    )
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    answers: Mapped[dict[str, object]] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )
    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    __table_args__ = (
        CheckConstraint("score between 0 and 100", name="ck_quiz_attempts_score_range"),
        Index(
            "ix_quiz_attempts_user_quiz_submitted",
            "user_id",
            "quiz_id",
            text("submitted_at DESC"),
        ),
    )


class LessonProgress(TimestampMixin, Base):
    __tablename__ = "lesson_progress"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    lesson_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("lessons.id", ondelete="CASCADE"),
        primary_key=True,
    )
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, default="not_started", server_default=text("'not_started'")
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    feynman_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    time_spent_s: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default=text("0")
    )

    __table_args__ = (
        CheckConstraint(
            "status in ('not_started','in_progress','completed')",
            name="ck_lesson_progress_status",
        ),
        CheckConstraint("time_spent_s >= 0", name="ck_lesson_progress_time_non_negative"),
        Index("ix_lesson_progress_user_status", "user_id", "status"),
    )


class Achievement(TimestampMixin, Base):
    __tablename__ = "achievements"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    code: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    condition: Mapped[dict[str, object]] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )

    __table_args__ = (
        UniqueConstraint("code", name="uq_achievements_code"),
        CheckConstraint("length(code) > 0", name="ck_achievements_code_not_empty"),
    )


class UserAchievement(TimestampMixin, Base):
    __tablename__ = "user_achievements"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    achievement_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("achievements.id", ondelete="CASCADE"), nullable=False
    )
    earned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    __table_args__ = (
        UniqueConstraint("user_id", "achievement_id", name="uq_user_achievements_user_achievement"),
        Index("ix_user_achievements_user_id", "user_id"),
    )


class Streak(TimestampMixin, Base):
    __tablename__ = "streaks"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    current: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default=text("0")
    )
    longest: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default=text("0")
    )
    last_active_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    __table_args__ = (
        CheckConstraint("current >= 0", name="ck_streaks_current_non_negative"),
        CheckConstraint("longest >= 0", name="ck_streaks_longest_non_negative"),
        CheckConstraint("longest >= current", name="ck_streaks_longest_not_less_than_current"),
    )


class ReviewCard(TimestampMixin, Base):
    __tablename__ = "review_cards"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    question_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("questions.id", ondelete="CASCADE"), nullable=False
    )
    ease: Mapped[float] = mapped_column(Float, nullable=False, default=2.5)
    interval_days: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    repetitions: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    __table_args__ = (
        UniqueConstraint("user_id", "question_id", name="uq_review_cards_user_question"),
        CheckConstraint("ease >= 1.3", name="ck_review_cards_ease_minimum"),
        CheckConstraint("interval_days >= 0", name="ck_review_cards_interval_non_negative"),
        CheckConstraint("repetitions >= 0", name="ck_review_cards_repetitions_non_negative"),
        Index("ix_review_cards_user_due", "user_id", "due_at"),
    )


class PracticeTask(TimestampMixin, Base):
    __tablename__ = "practice_tasks"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    lesson_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("lessons.id", ondelete="CASCADE"), nullable=False
    )
    kind: Mapped[str] = mapped_column(String(32), nullable=False, default="pyodide")
    starter_code: Mapped[str] = mapped_column(Text, nullable=False, default="")
    tests: Mapped[list[dict[str, object]]] = mapped_column(
        JSONB, nullable=False, default=list, server_default=text("'[]'::jsonb")
    )

    __table_args__ = (
        UniqueConstraint("lesson_id", name="uq_practice_tasks_lesson_id"),
        CheckConstraint("kind in ('pyodide')", name="ck_practice_tasks_kind"),
        CheckConstraint("length(starter_code) > 0", name="ck_practice_tasks_starter_not_empty"),
        Index("ix_practice_tasks_lesson_id", "lesson_id"),
    )
