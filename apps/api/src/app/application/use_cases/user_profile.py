from uuid import UUID

from app.application.ports.auth import AuthRepository, AuthUnitOfWork, SecurityProvider
from app.domain.entities.auth import AuthUser
from app.domain.exceptions.auth import UserNotFoundError


class GetUserProfile:
    def __init__(self, repository: AuthRepository, security: SecurityProvider) -> None:
        self._repository = repository
        self._security = security

    async def execute(self, access_token: str) -> AuthUser:
        user_id = self._security.decode_access_token(access_token)
        user = await self._repository.get_user_by_id(user_id)
        if user is None or not user.is_active:
            raise UserNotFoundError()
        return user


class UpdateUserProfile:
    def __init__(
        self,
        repository: AuthRepository,
        uow: AuthUnitOfWork,
        security: SecurityProvider,
    ) -> None:
        self._repository = repository
        self._uow = uow
        self._security = security

    async def execute(
        self,
        access_token: str,
        *,
        display_name: str | None,
        locale: str | None,
        daily_goal_lessons: int | None,
    ) -> AuthUser:
        user_id: UUID = self._security.decode_access_token(access_token)
        user = await self._repository.update_user_profile(
            user_id,
            display_name=display_name,
            locale=locale,
            daily_goal_lessons=daily_goal_lessons,
        )
        if user is None or not user.is_active:
            raise UserNotFoundError()
        await self._uow.commit()
        return user
