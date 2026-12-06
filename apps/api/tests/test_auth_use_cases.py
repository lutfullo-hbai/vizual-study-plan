from dataclasses import replace
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest

from app.application.use_cases.auth import LoginUser, LogoutUser, RefreshUserSession, RegisterUser
from app.application.use_cases.user_profile import GetUserProfile, UpdateUserProfile
from app.domain.entities.auth import AuthUser, RefreshSession
from app.domain.exceptions.auth import (
    EmailAlreadyExistsError,
    InvalidCredentialsError,
    InvalidRefreshTokenError,
)


class FakeRepository:
    def __init__(self) -> None:
        self.user: AuthUser | None = None
        self.tokens: dict[str, RefreshSession] = {}

    async def get_user_by_email(self, email: str) -> AuthUser | None:
        if self.user is not None and self.user.email == email:
            return self.user
        return None

    async def get_user_by_id(self, user_id: UUID) -> AuthUser | None:
        return self.user if self.user is not None and self.user.id == user_id else None

    async def update_user_profile(
        self,
        user_id: UUID,
        *,
        display_name: str | None,
        locale: str | None,
        daily_goal_lessons: int | None,
    ) -> AuthUser | None:
        if self.user is None or self.user.id != user_id:
            return None
        self.user = replace(
            self.user,
            display_name=(
                self.user.display_name if display_name is None else display_name
            ),
            locale=self.user.locale if locale is None else locale,
            daily_goal_lessons=(
                self.user.daily_goal_lessons
                if daily_goal_lessons is None
                else daily_goal_lessons
            ),
        )
        return self.user

    async def create_user(
        self, *, email: str, password_hash: str, display_name: str
    ) -> AuthUser:
        self.user = AuthUser(uuid4(), email, password_hash, display_name, "learner", True)
        return self.user

    async def add_refresh_token(
        self, *, user_id: UUID, token_hash: str, expires_at: datetime
    ) -> None:
        self.tokens[token_hash] = RefreshSession(uuid4(), user_id, expires_at, None)

    async def get_active_refresh_token(self, token_hash: str) -> RefreshSession | None:
        token = self.tokens.get(token_hash)
        return token if token is not None and token.revoked_at is None else None

    async def revoke_refresh_token(self, token_id: UUID, *, revoked_at: datetime) -> None:
        for token_hash, token in self.tokens.items():
            if token.id == token_id:
                self.tokens[token_hash] = replace(token, revoked_at=revoked_at)
                return


class FakeUnitOfWork:
    def __init__(self) -> None:
        self.commits = 0

    async def commit(self) -> None:
        self.commits += 1


class FakeSecurity:
    def __init__(self) -> None:
        self.refresh_count = 0

    def hash_password(self, password: str) -> str:
        return f"hashed:{password}"

    def verify_password(self, password: str, encoded: str) -> bool:
        return encoded == self.hash_password(password)

    def create_access_token(self, subject: str) -> str:
        return f"access:{subject}"

    def decode_access_token(self, token: str) -> UUID:
        return UUID(token.removeprefix("access:"))

    def new_refresh_token(self) -> str:
        self.refresh_count += 1
        return f"refresh-{self.refresh_count}"

    def hash_refresh_token(self, token: str) -> str:
        return f"hash:{token}"


def build_auth_dependencies() -> tuple[FakeRepository, FakeUnitOfWork, FakeSecurity]:
    return FakeRepository(), FakeUnitOfWork(), FakeSecurity()


@pytest.mark.asyncio
async def test_register_normalizes_email_and_stores_only_refresh_hash() -> None:
    repository, uow, security = build_auth_dependencies()
    use_case = RegisterUser(repository, uow, security, timedelta(days=14))

    result = await use_case.execute(
        email="  LEARNER@example.com ", password="correct-horse", display_name=" Learner "
    )

    assert result.user.email == "learner@example.com"
    assert result.user.password_hash == "hashed:correct-horse"
    assert result.tokens.refresh_token == "refresh-1"
    assert "hash:refresh-1" in repository.tokens
    assert "refresh-1" not in repository.tokens
    assert uow.commits == 1


@pytest.mark.asyncio
async def test_register_rejects_existing_email() -> None:
    repository, uow, security = build_auth_dependencies()
    use_case = RegisterUser(repository, uow, security, timedelta(days=14))
    await use_case.execute(email="learner@example.com", password="password", display_name="Learner")

    with pytest.raises(EmailAlreadyExistsError):
        await use_case.execute(
            email="LEARNER@example.com", password="password", display_name="Learner"
        )

    assert uow.commits == 1


@pytest.mark.asyncio
async def test_login_rejects_incorrect_password() -> None:
    repository, uow, security = build_auth_dependencies()
    await RegisterUser(repository, uow, security, timedelta(days=14)).execute(
        email="learner@example.com", password="correct", display_name="Learner"
    )
    use_case = LoginUser(repository, uow, security, timedelta(days=14))

    with pytest.raises(InvalidCredentialsError):
        await use_case.execute(email="learner@example.com", password="incorrect")

    assert uow.commits == 1


@pytest.mark.asyncio
async def test_refresh_rotates_and_revokes_the_previous_token() -> None:
    repository, uow, security = build_auth_dependencies()
    await RegisterUser(repository, uow, security, timedelta(days=14)).execute(
        email="learner@example.com", password="correct", display_name="Learner"
    )
    use_case = RefreshUserSession(repository, uow, security, timedelta(days=14))

    tokens = await use_case.execute("refresh-1")

    assert tokens.refresh_token == "refresh-2"
    assert await repository.get_active_refresh_token("hash:refresh-1") is None
    assert await repository.get_active_refresh_token("hash:refresh-2") is not None
    assert uow.commits == 2

    with pytest.raises(InvalidRefreshTokenError):
        await use_case.execute("refresh-1")


@pytest.mark.asyncio
async def test_expired_refresh_token_is_rejected() -> None:
    repository, uow, security = build_auth_dependencies()
    await RegisterUser(repository, uow, security, timedelta(days=14)).execute(
        email="learner@example.com", password="correct", display_name="Learner"
    )
    repository.tokens["hash:expired"] = RefreshSession(
        uuid4(), repository.user.id, datetime.now(UTC) - timedelta(seconds=1), None
    )

    with pytest.raises(InvalidRefreshTokenError):
        await RefreshUserSession(repository, uow, security, timedelta(days=14)).execute("expired")


@pytest.mark.asyncio
async def test_logout_revokes_active_refresh_token() -> None:
    repository, uow, security = build_auth_dependencies()
    await RegisterUser(repository, uow, security, timedelta(days=14)).execute(
        email="learner@example.com", password="correct", display_name="Learner"
    )

    await LogoutUser(repository, uow, security).execute("refresh-1")

    assert await repository.get_active_refresh_token("hash:refresh-1") is None
    assert uow.commits == 2


@pytest.mark.asyncio
async def test_get_profile_resolves_user_from_access_token() -> None:
    repository, uow, security = build_auth_dependencies()
    registered = await RegisterUser(repository, uow, security, timedelta(days=14)).execute(
        email="learner@example.com", password="correct", display_name="Learner"
    )

    profile = await GetUserProfile(repository, security).execute(
        registered.tokens.access_token
    )

    assert profile.id == registered.user.id
    assert profile.locale == "uz"
    assert profile.daily_goal_lessons == 1


@pytest.mark.asyncio
async def test_update_profile_persists_name_locale_and_daily_goal() -> None:
    repository, uow, security = build_auth_dependencies()
    registered = await RegisterUser(repository, uow, security, timedelta(days=14)).execute(
        email="learner@example.com", password="correct", display_name="Learner"
    )

    profile = await UpdateUserProfile(repository, uow, security).execute(
        registered.tokens.access_token,
        display_name="New name",
        locale="en",
        daily_goal_lessons=3,
    )

    assert profile.display_name == "New name"
    assert profile.locale == "en"
    assert profile.daily_goal_lessons == 3
    assert uow.commits == 2
