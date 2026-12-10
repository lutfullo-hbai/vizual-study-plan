from dataclasses import dataclass
from datetime import timedelta
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.ports.embedding import EmbeddingPort
from app.application.ports.llm import LlmPort
from app.application.use_cases.auth import (
    LoginUser,
    LogoutUser,
    RefreshUserSession,
    RegisterUser,
)
from app.application.use_cases.list_content_imports import ListContentImports
from app.application.use_cases.run_content_import import RunContentImport
from app.application.use_cases.user_profile import GetUserProfile, UpdateUserProfile
from app.core.config import settings
from app.infrastructure.content.mounted_content_source import MountedContentSource
from app.infrastructure.db.repositories.auth_repository import SqlAlchemyAuthRepository
from app.infrastructure.db.repositories.content_import_repository import (
    SqlAlchemyContentImportRepository,
)
from app.infrastructure.db.repositories.import_history_repository import (
    SqlAlchemyImportHistoryRepository,
)
from app.infrastructure.db.session import get_db_session
from app.infrastructure.db.uow import UnitOfWork
from app.infrastructure.embeddings import build_embedding_port
from app.infrastructure.llm import build_llm_port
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


@dataclass(frozen=True, slots=True)
class ContentImportUseCases:
    run_import: RunContentImport
    list_imports: ListContentImports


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


def get_content_import_use_cases(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> ContentImportUseCases:
    history = SqlAlchemyImportHistoryRepository(session)
    return ContentImportUseCases(
        run_import=RunContentImport(
            MountedContentSource(settings.content_dir),
            SqlAlchemyContentImportRepository(session),
            history,
            UnitOfWork(session),
        ),
        list_imports=ListContentImports(history),
    )


def get_llm_port() -> LlmPort:
    return build_llm_port(settings)


def get_embedding_port() -> EmbeddingPort:
    return build_embedding_port(settings)
