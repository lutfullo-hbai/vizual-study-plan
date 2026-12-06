import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, ForeignKey, Index, String, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base
from app.infrastructure.db.model_utils import TimestampMixin, uuid_pk


class ContentImport(TimestampMixin, Base):
    __tablename__ = "content_imports"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid_pk)
    requested_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    commit_sha: Mapped[str] = mapped_column(String(64), nullable=False)
    idempotency_key: Mapped[str] = mapped_column(String(128), nullable=False)
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, default="running", server_default=text("'running'")
    )
    stats: Mapped[dict[str, int]] = mapped_column(JSONB, nullable=False, default=dict)
    finished_at: Mapped[datetime | None] = mapped_column(nullable=True)

    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_content_imports_idempotency_key"),
        CheckConstraint(
            "status in ('running','succeeded','failed')",
            name="ck_content_imports_status",
        ),
        CheckConstraint(
            "length(commit_sha) in (40,64) and commit_sha !~ '[^0-9a-f]'",
            name="ck_content_imports_commit_sha",
        ),
        Index("ix_content_imports_requested_by", "requested_by"),
    )
