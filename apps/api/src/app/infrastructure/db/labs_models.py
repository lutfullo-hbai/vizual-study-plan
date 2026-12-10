import uuid

from sqlalchemy import (
    CheckConstraint,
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
from app.infrastructure.db.model_utils import TimestampMixin, uuid_pk

LAB_DIFFICULTIES = ("beginner", "intermediate", "advanced")
LAB_RUNNER_KINDS = ("pyodide", "terminal")


class Lab(TimestampMixin, Base):
    __tablename__ = "labs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    module_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("modules.id", ondelete="CASCADE"), nullable=False
    )
    slug: Mapped[str] = mapped_column(String(120), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    difficulty: Mapped[str] = mapped_column(String(32), nullable=False, default="beginner")
    runner_kind: Mapped[str] = mapped_column(String(32), nullable=False, default="pyodide")

    __table_args__ = (
        UniqueConstraint("module_id", "slug", name="uq_labs_module_slug"),
        CheckConstraint(
            "slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'",
            name="ck_labs_slug_pattern",
        ),
        CheckConstraint(
            "difficulty in ('beginner','intermediate','advanced')",
            name="ck_labs_difficulty",
        ),
        CheckConstraint("runner_kind in ('pyodide','terminal')", name="ck_labs_runner_kind"),
        Index("ix_labs_module_id", "module_id"),
    )


class LabStep(TimestampMixin, Base):
    __tablename__ = "lab_steps"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    lab_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("labs.id", ondelete="CASCADE"), nullable=False
    )
    order_no: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    instruction: Mapped[str] = mapped_column(Text, nullable=False)
    checker: Mapped[dict[str, object]] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )

    __table_args__ = (
        UniqueConstraint("lab_id", "order_no", name="uq_lab_steps_lab_order"),
        CheckConstraint("order_no >= 0", name="ck_lab_steps_order_non_negative"),
        Index("ix_lab_steps_lab_id", "lab_id"),
    )


class LabSubmission(TimestampMixin, Base):
    __tablename__ = "lab_submissions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    lab_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("labs.id", ondelete="CASCADE"), nullable=False
    )
    step_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("lab_steps.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="passed")
    result: Mapped[dict[str, object]] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )
    duration_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)

    __table_args__ = (
        CheckConstraint("status in ('passed','failed')", name="ck_lab_submissions_status"),
        CheckConstraint(
            "duration_ms is null or duration_ms >= 0",
            name="ck_lab_submissions_duration_non_negative",
        ),
        Index("ix_lab_submissions_user_lab", "user_id", "lab_id"),
        Index("ix_lab_submissions_user_step", "user_id", "step_id"),
    )
