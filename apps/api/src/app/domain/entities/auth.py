from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True, slots=True)
class AuthUser:
    id: UUID
    email: str
    password_hash: str | None
    display_name: str
    role: str
    is_active: bool
    locale: str = "uz"
    daily_goal_lessons: int = 1


@dataclass(frozen=True, slots=True)
class RefreshSession:
    id: UUID
    user_id: UUID
    expires_at: datetime
    revoked_at: datetime | None
