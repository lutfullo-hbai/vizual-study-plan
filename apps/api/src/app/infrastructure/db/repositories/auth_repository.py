from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.auth import AuthUser, RefreshSession
from app.domain.exceptions.auth import EmailAlreadyExistsError
from app.infrastructure.db.models import RefreshToken, User


class SqlAlchemyAuthRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_user_by_email(self, email: str) -> AuthUser | None:
        stmt = select(User).where(User.email == email, User.deleted_at.is_(None))
        user = (await self._session.execute(stmt)).scalar_one_or_none()
        return self._user_entity(user) if user is not None else None

    async def get_user_by_id(self, user_id: UUID) -> AuthUser | None:
        stmt = select(User).where(User.id == user_id, User.deleted_at.is_(None))
        user = (await self._session.execute(stmt)).scalar_one_or_none()
        return self._user_entity(user) if user is not None else None

    async def create_user(
        self, *, email: str, password_hash: str, display_name: str
    ) -> AuthUser:
        user = User(email=email, password_hash=password_hash, display_name=display_name)
        self._session.add(user)
        try:
            await self._session.flush()
        except IntegrityError as exc:
            await self._session.rollback()
            if getattr(exc.orig, "constraint_name", None) == "users_email_key":
                raise EmailAlreadyExistsError() from exc
            raise
        return self._user_entity(user)

    async def update_user_profile(
        self,
        user_id: UUID,
        *,
        display_name: str | None,
        locale: str | None,
        daily_goal_lessons: int | None,
    ) -> AuthUser | None:
        user = await self._session.get(User, user_id)
        if user is None or user.deleted_at is not None:
            return None
        if display_name is not None:
            user.display_name = display_name
        if locale is not None:
            user.locale = locale
        if daily_goal_lessons is not None:
            user.daily_goal_lessons = daily_goal_lessons
        await self._session.flush()
        return self._user_entity(user)

    async def add_refresh_token(
        self, *, user_id: UUID, token_hash: str, expires_at: datetime
    ) -> None:
        self._session.add(
            RefreshToken(user_id=user_id, token_hash=token_hash, expires_at=expires_at)
        )
        await self._session.flush()

    async def get_active_refresh_token(self, token_hash: str) -> RefreshSession | None:
        stmt = (
            select(RefreshToken)
            .where(
                RefreshToken.token_hash == token_hash,
                RefreshToken.revoked_at.is_(None),
            )
            .with_for_update()
        )
        token = (await self._session.execute(stmt)).scalar_one_or_none()
        if token is None:
            return None
        return RefreshSession(
            id=token.id,
            user_id=token.user_id,
            expires_at=token.expires_at,
            revoked_at=token.revoked_at,
        )

    async def revoke_refresh_token(self, token_id: UUID, *, revoked_at: datetime) -> None:
        token = await self._session.get(RefreshToken, token_id)
        if token is not None:
            token.revoked_at = revoked_at
            await self._session.flush()

    @staticmethod
    def _user_entity(user: User) -> AuthUser:
        return AuthUser(
            id=user.id,
            email=user.email,
            password_hash=user.password_hash,
            display_name=user.display_name,
            role=user.role,
            is_active=user.is_active,
            locale=user.locale,
            daily_goal_lessons=user.daily_goal_lessons,
        )
