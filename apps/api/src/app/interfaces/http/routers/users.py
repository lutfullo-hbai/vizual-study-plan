from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.domain.entities.auth import AuthUser
from app.domain.exceptions.auth import InvalidAccessTokenError
from app.interfaces.http.dependencies import (
    UserProfileUseCases,
    get_user_profile_use_cases,
)
from app.interfaces.http.schemas.users import UserProfileOut, UserProfilePatch

router = APIRouter(prefix="/api/v1/users", tags=["users"])
bearer_scheme = HTTPBearer(auto_error=False)
BearerCredentials = Annotated[
    HTTPAuthorizationCredentials | None, Depends(bearer_scheme)
]
ProfileCases = Annotated[UserProfileUseCases, Depends(get_user_profile_use_cases)]


def _profile_out(user: AuthUser) -> UserProfileOut:
    return UserProfileOut(
        id=user.id,
        email=user.email,
        display_name=user.display_name,
        locale=user.locale,
        daily_goal_lessons=user.daily_goal_lessons,
        role=user.role,
    )


def _access_token(credentials: HTTPAuthorizationCredentials | None) -> str:
    if credentials is None:
        raise InvalidAccessTokenError()
    return credentials.credentials


@router.get("/me", response_model=UserProfileOut)
async def get_current_user(
    credentials: BearerCredentials,
    use_cases: ProfileCases,
) -> UserProfileOut:
    user = await use_cases.get_profile.execute(_access_token(credentials))
    return _profile_out(user)


@router.patch("/me", response_model=UserProfileOut)
async def update_current_user(
    payload: UserProfilePatch,
    credentials: BearerCredentials,
    use_cases: ProfileCases,
) -> UserProfileOut:
    user = await use_cases.update_profile.execute(
        _access_token(credentials),
        display_name=payload.display_name,
        locale=payload.locale,
        daily_goal_lessons=payload.daily_goal_lessons,
    )
    return _profile_out(user)
