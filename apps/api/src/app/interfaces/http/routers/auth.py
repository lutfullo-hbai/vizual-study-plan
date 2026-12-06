from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, Request, Response, status

from app.application.use_cases.auth import AuthResult
from app.core.config import settings
from app.domain.exceptions.auth import InvalidAuthOriginError, InvalidRefreshTokenError
from app.interfaces.http.dependencies import AuthUseCases, get_auth_use_cases
from app.interfaces.http.schemas.auth import (
    AuthResponse,
    AuthUserOut,
    LoginRequest,
    RefreshResponse,
    RegisterRequest,
)

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])
AuthCases = Annotated[AuthUseCases, Depends(get_auth_use_cases)]
REFRESH_COOKIE = "refresh_token"
REFRESH_COOKIE_PATH = "/api/v1/auth"
COOKIE_MAX_AGE = settings.refresh_token_days * 24 * 60 * 60


def _set_refresh_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=REFRESH_COOKIE,
        value=token,
        max_age=COOKIE_MAX_AGE,
        httponly=True,
        secure=settings.app_env in {"production", "prod"},
        samesite="lax",
        path=REFRESH_COOKIE_PATH,
    )


def _clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(
        key=REFRESH_COOKIE,
        httponly=True,
        secure=settings.app_env in {"production", "prod"},
        samesite="lax",
        path=REFRESH_COOKIE_PATH,
    )


def _validate_origin(request: Request) -> None:
    origin = request.headers.get("origin")
    if origin is None or origin.rstrip("/") not in settings.cors_origins_list:
        raise InvalidAuthOriginError()


def _auth_response(result: AuthResult, response: Response) -> AuthResponse:
    _set_refresh_cookie(response, result.tokens.refresh_token)
    return AuthResponse(
        user=AuthUserOut(
            id=str(result.user.id),
            email=result.user.email,
            display_name=result.user.display_name,
            role=result.user.role,
        ),
        access_token=result.tokens.access_token,
    )


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequest,
    request: Request,
    response: Response,
    use_cases: AuthCases,
) -> AuthResponse:
    _validate_origin(request)
    result = await use_cases.register.execute(
        email=str(payload.email),
        password=payload.password,
        display_name=payload.display_name,
    )
    return _auth_response(result, response)


@router.post("/login", response_model=AuthResponse)
async def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    use_cases: AuthCases,
) -> AuthResponse:
    _validate_origin(request)
    result = await use_cases.login.execute(email=str(payload.email), password=payload.password)
    return _auth_response(result, response)


@router.post("/refresh", response_model=RefreshResponse)
async def refresh(
    request: Request,
    response: Response,
    use_cases: AuthCases,
    refresh_token: Annotated[str | None, Cookie(alias=REFRESH_COOKIE)] = None,
) -> RefreshResponse:
    _validate_origin(request)
    if refresh_token is None:
        raise InvalidRefreshTokenError()
    tokens = await use_cases.refresh.execute(refresh_token)
    _set_refresh_cookie(response, tokens.refresh_token)
    return RefreshResponse(access_token=tokens.access_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT, response_model=None)
async def logout(
    request: Request,
    response: Response,
    use_cases: AuthCases,
    refresh_token: Annotated[str | None, Cookie(alias=REFRESH_COOKIE)] = None,
) -> Response:
    _validate_origin(request)
    if refresh_token is not None:
        await use_cases.logout.execute(refresh_token)
    _clear_refresh_cookie(response)
    response.status_code = status.HTTP_204_NO_CONTENT
    return response
