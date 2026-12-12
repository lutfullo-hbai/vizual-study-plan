from datetime import datetime
from typing import Protocol
from uuid import UUID

from app.domain.entities.auth import AuthUser, RefreshSession


class AuthRepository(Protocol):
    async def get_user_by_email(self, email: str) -> AuthUser | None: ...

    async def get_user_by_id(self, user_id: UUID) -> AuthUser | None: ...

    async def create_user(
        self, *, email: str, password_hash: str, display_name: str
    ) -> AuthUser: ...

    async def update_user_profile(
        self,
        user_id: UUID,
        *,
        display_name: str | None,
        locale: str | None,
        daily_goal_lessons: int | None,
    ) -> AuthUser | None: ...

    async def add_refresh_token(
        self, *, user_id: UUID, token_hash: str, expires_at: datetime
    ) -> None: ...

    async def get_active_refresh_token(self, token_hash: str) -> RefreshSession | None: ...

    async def revoke_refresh_token(self, token_id: UUID, *, revoked_at: datetime) -> None: ...


class AuthUnitOfWork(Protocol):
    async def commit(self) -> None: ...


class SecurityProvider(Protocol):
    def hash_password(self, password: str) -> str: ...

    def verify_password(self, password: str, encoded: str) -> bool: ...

    def create_access_token(self, subject: str) -> str: ...

    def decode_access_token(self, token: str) -> UUID: ...

    def new_refresh_token(self) -> str: ...

    def hash_refresh_token(self, token: str) -> str: ...
