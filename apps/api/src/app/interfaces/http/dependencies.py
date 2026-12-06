from dataclasses import dataclass
from datetime import timedelta
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.use_cases.auth import (
    LoginUser,
    LogoutUser,
    RefreshUserSession,
    RegisterUser,
)
from app.application.use_cases.user_profile import GetUserProfile, UpdateUserProfile
from app.core.config import settings
from app.infrastructure.db.repositories.auth_repository import SqlAlchemyAuthRepository
from app.infrastructure.db.session import get_db_session
from app.infrastructure.db.uow import UnitOfWork
from app.infrastructure.security import provide_security


@dataclass(frozen=True, slots=True)
class AuthUseCases:
    register: RegisterUser
    login: LoginUser
    refresh: RefreshUserSession
    logout: LogoutUser


@dataclass(frozen=True, slots=True)
class UserProfileUseCases:
    get_profile: GetUserProfile
    update_profile: UpdateUserProfile


def get_auth_use_cases(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> AuthUseCases:
    repository = SqlAlchemyAuthRepository(session)
    uow = UnitOfWork(session)
    security = provide_security()
    refresh_ttl = timedelta(days=settings.refresh_token_days)
    return AuthUseCases(
        register=RegisterUser(repository, uow, security, refresh_ttl),
        login=LoginUser(repository, uow, security, refresh_ttl),
        refresh=RefreshUserSession(repository, uow, security, refresh_ttl),
        logout=LogoutUser(repository, uow, security),
    )


def get_user_profile_use_cases(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> UserProfileUseCases:
    repository = SqlAlchemyAuthRepository(session)
    uow = UnitOfWork(session)
    security = provide_security()
    return UserProfileUseCases(
        get_profile=GetUserProfile(repository, security),
        update_profile=UpdateUserProfile(repository, uow, security),
    )
