from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import UUID

from app.application.ports.auth import AuthRepository, AuthUnitOfWork, SecurityProvider
from app.domain.entities.auth import AuthUser
from app.domain.exceptions.auth import (
    EmailAlreadyExistsError,
    InvalidCredentialsError,
    InvalidRefreshTokenError,
)


@dataclass(frozen=True, slots=True)
class AuthTokens:
    access_token: str
    refresh_token: str


@dataclass(frozen=True, slots=True)
class AuthResult:
    user: AuthUser
    tokens: AuthTokens


async def _issue_tokens(
    *,
    user_id: UUID,
    repository: AuthRepository,
    uow: AuthUnitOfWork,
    security: SecurityProvider,
    refresh_token_ttl: timedelta,
) -> AuthTokens:
    access_token = security.create_access_token(str(user_id))
    refresh_token = security.new_refresh_token()
    await repository.add_refresh_token(
        user_id=user_id,
        token_hash=security.hash_refresh_token(refresh_token),
        expires_at=datetime.now(UTC) + refresh_token_ttl,
    )
    await uow.commit()
    return AuthTokens(access_token=access_token, refresh_token=refresh_token)


class RegisterUser:
    def __init__(
        self,
        repository: AuthRepository,
        uow: AuthUnitOfWork,
        security: SecurityProvider,
        refresh_token_ttl: timedelta,
    ) -> None:
        self._repository = repository
        self._uow = uow
        self._security = security
        self._refresh_token_ttl = refresh_token_ttl

    async def execute(self, *, email: str, password: str, display_name: str) -> AuthResult:
        normalized_email = email.strip().lower()
        if await self._repository.get_user_by_email(normalized_email) is not None:
            raise EmailAlreadyExistsError()
        user = await self._repository.create_user(
            email=normalized_email,
            password_hash=self._security.hash_password(password),
            display_name=display_name.strip(),
        )
        tokens = await _issue_tokens(
            user_id=user.id,
            repository=self._repository,
            uow=self._uow,
            security=self._security,
            refresh_token_ttl=self._refresh_token_ttl,
        )
        return AuthResult(user=user, tokens=tokens)


class LoginUser:
    def __init__(
        self,
        repository: AuthRepository,
        uow: AuthUnitOfWork,
        security: SecurityProvider,
        refresh_token_ttl: timedelta,
    ) -> None:
        self._repository = repository
        self._uow = uow
        self._security = security
        self._refresh_token_ttl = refresh_token_ttl

    async def execute(self, *, email: str, password: str) -> AuthResult:
        user = await self._repository.get_user_by_email(email.strip().lower())
        if (
            user is None
            or not user.is_active
            or user.password_hash is None
            or not self._security.verify_password(password, user.password_hash)
        ):
            raise InvalidCredentialsError()
        tokens = await _issue_tokens(
            user_id=user.id,
            repository=self._repository,
            uow=self._uow,
            security=self._security,
            refresh_token_ttl=self._refresh_token_ttl,
        )
        return AuthResult(user=user, tokens=tokens)


class RefreshUserSession:
    def __init__(
        self,
        repository: AuthRepository,
        uow: AuthUnitOfWork,
        security: SecurityProvider,
        refresh_token_ttl: timedelta,
    ) -> None:
        self._repository = repository
        self._uow = uow
        self._security = security
        self._refresh_token_ttl = refresh_token_ttl

    async def execute(self, refresh_token: str) -> AuthTokens:
        token_hash = self._security.hash_refresh_token(refresh_token)
        session = await self._repository.get_active_refresh_token(token_hash)
        now = datetime.now(UTC)
        if session is None or session.expires_at <= now:
            raise InvalidRefreshTokenError()
        user = await self._repository.get_user_by_id(session.user_id)
        if user is None or not user.is_active:
            raise InvalidRefreshTokenError()
        await self._repository.revoke_refresh_token(session.id, revoked_at=now)
        return await _issue_tokens(
            user_id=user.id,
            repository=self._repository,
            uow=self._uow,
            security=self._security,
            refresh_token_ttl=self._refresh_token_ttl,
        )


class LogoutUser:
    def __init__(
        self,
        repository: AuthRepository,
        uow: AuthUnitOfWork,
        security: SecurityProvider,
    ) -> None:
        self._repository = repository
        self._uow = uow
        self._security = security

    async def execute(self, refresh_token: str) -> None:
        token = await self._repository.get_active_refresh_token(
            self._security.hash_refresh_token(refresh_token)
        )
        if token is None:
            return
        await self._repository.revoke_refresh_token(token.id, revoked_at=datetime.now(UTC))
        await self._uow.commit()
