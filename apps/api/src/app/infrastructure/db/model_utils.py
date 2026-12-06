import secrets
import uuid
from datetime import datetime
from time import time_ns

from sqlalchemy import DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

UUID_TIMESTAMP_MASK = (1 << 48) - 1
UUID_VERSION_7 = 0x7
UUID_VERSION_SHIFT = 76
UUID_VARIANT_RFC_4122 = 0b10
UUID_VARIANT_SHIFT = 62
UUID_RANDOM_A_BITS = 12
UUID_RANDOM_B_BITS = 62


def uuid_pk() -> uuid.UUID:
    timestamp_ms = (time_ns() // 1_000_000) & UUID_TIMESTAMP_MASK
    random_a = secrets.randbits(UUID_RANDOM_A_BITS)
    random_b = secrets.randbits(UUID_RANDOM_B_BITS)
    value = (
        (timestamp_ms << 80)
        | (UUID_VERSION_7 << UUID_VERSION_SHIFT)
        | (random_a << 64)
        | (UUID_VARIANT_RFC_4122 << UUID_VARIANT_SHIFT)
        | random_b
    )
    return uuid.UUID(int=value)


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )
