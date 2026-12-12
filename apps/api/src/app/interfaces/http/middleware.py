import uuid
from collections.abc import Awaitable, Callable

import structlog
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from app.domain.exceptions.auth import (
    AdminAccessRequiredError,
    EmailAlreadyExistsError,
    InvalidAccessTokenError,
    InvalidAuthOriginError,
    InvalidCredentialsError,
    InvalidRefreshTokenError,
    UserNotFoundError,
)
from app.domain.exceptions.catalog import CatalogAmbiguousError, CatalogNotFoundError
from app.domain.exceptions.import_history import (
    ContentImportConflictError,
    ContentImportFailedError,
)
from app.domain.exceptions.llm import DailyTokenLimitError, LlmTimeoutError, LlmUnavailableError


class RequestContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        request_id = request.headers.get("x-request-id") or str(uuid.uuid4())
        request.state.request_id = request_id
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(
            request_id=request_id,
            method=request.method,
            path=request.url.path,
        )
        response = await call_next(request)
        response.headers["x-request-id"] = request_id
        return response


def problem(
    *,
    status: int,
    title: str,
    detail: str,
    code: str,
    request_id: str,
    type_: str = "about:blank",
) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        media_type="application/problem+json",
        content={
            "type": type_,
            "title": title,
            "status": status,
            "detail": detail,
            "code": code,
            "request_id": request_id,
        },
    )


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(InvalidAccessTokenError)
    async def invalid_access_token_handler(
        request: Request, exc: InvalidAccessTokenError
    ) -> JSONResponse:
        return problem(
            status=401,
            title="Invalid access token",
            detail=str(exc),
            code="invalid_access_token",
            request_id=getattr(request.state, "request_id", "unknown"),
        )

    @app.exception_handler(AdminAccessRequiredError)
    async def admin_access_required_handler(
        request: Request, exc: AdminAccessRequiredError
    ) -> JSONResponse:
        return problem(
            status=403,
            title="Administrator access required",
            detail=str(exc),
            code="admin_access_required",
            request_id=getattr(request.state, "request_id", "unknown"),
        )

    @app.exception_handler(ContentImportConflictError)
    async def content_import_conflict_handler(
        request: Request, exc: ContentImportConflictError
    ) -> JSONResponse:
        return problem(
            status=409,
            title="Content import conflict",
            detail=str(exc),
            code="content_import_conflict",
            request_id=getattr(request.state, "request_id", "unknown"),
        )

    @app.exception_handler(ContentImportFailedError)
    async def content_import_failed_handler(
        request: Request, exc: ContentImportFailedError
    ) -> JSONResponse:
        return problem(
            status=422,
            title="Content import failed",
            detail=str(exc),
            code="content_import_failed",
            request_id=getattr(request.state, "request_id", "unknown"),
        )

    @app.exception_handler(UserNotFoundError)
    async def user_not_found_handler(request: Request, exc: UserNotFoundError) -> JSONResponse:
        return problem(
            status=404,
            title="User not found",
            detail=str(exc),
            code="user_not_found",
            request_id=getattr(request.state, "request_id", "unknown"),
        )

    @app.exception_handler(EmailAlreadyExistsError)
    async def email_exists_handler(request: Request, exc: EmailAlreadyExistsError) -> JSONResponse:
        return problem(
            status=409,
            title="Account already exists",
            detail=str(exc),
            code="email_already_exists",
            request_id=getattr(request.state, "request_id", "unknown"),
        )

    @app.exception_handler(InvalidCredentialsError)
    async def invalid_credentials_handler(
        request: Request, exc: InvalidCredentialsError
    ) -> JSONResponse:
        return problem(
            status=401,
            title="Invalid credentials",
            detail=str(exc),
            code="invalid_credentials",
            request_id=getattr(request.state, "request_id", "unknown"),
        )

    @app.exception_handler(InvalidRefreshTokenError)
    async def invalid_refresh_token_handler(
        request: Request, exc: InvalidRefreshTokenError
    ) -> JSONResponse:
        return problem(
            status=401,
            title="Invalid refresh token",
            detail=str(exc),
            code="invalid_refresh_token",
            request_id=getattr(request.state, "request_id", "unknown"),
        )

    @app.exception_handler(InvalidAuthOriginError)
    async def invalid_origin_handler(request: Request, exc: InvalidAuthOriginError) -> JSONResponse:
        return problem(
            status=403,
            title="Origin not allowed",
            detail=str(exc),
            code="invalid_origin",
            request_id=getattr(request.state, "request_id", "unknown"),
        )

    @app.exception_handler(CatalogNotFoundError)
    async def not_found_handler(request: Request, exc: CatalogNotFoundError) -> JSONResponse:
        return problem(
            status=404,
            title="Resource not found",
            detail=str(exc),
            code="resource_not_found",
            request_id=getattr(request.state, "request_id", "unknown"),
        )

    @app.exception_handler(CatalogAmbiguousError)
    async def ambiguous_handler(request: Request, exc: CatalogAmbiguousError) -> JSONResponse:
        return problem(
            status=409,
            title="Resource is ambiguous",
            detail=str(exc),
            code="resource_ambiguous",
            request_id=getattr(request.state, "request_id", "unknown"),
        )

    @app.exception_handler(LlmTimeoutError)
    async def llm_timeout_handler(request: Request, exc: LlmTimeoutError) -> JSONResponse:
        return problem(
            status=504,
            title="LLM request timed out",
            detail=str(exc),
            code="llm_timeout",
            request_id=getattr(request.state, "request_id", "unknown"),
        )

    @app.exception_handler(LlmUnavailableError)
    async def llm_unavailable_handler(request: Request, exc: LlmUnavailableError) -> JSONResponse:
        return problem(
            status=502,
            title="LLM provider unavailable",
            detail=str(exc),
            code="llm_unavailable",
            request_id=getattr(request.state, "request_id", "unknown"),
        )

    @app.exception_handler(DailyTokenLimitError)
    async def daily_token_limit_handler(
        request: Request, exc: DailyTokenLimitError
    ) -> JSONResponse:
        return problem(
            status=429,
            title="Daily LLM token limit reached",
            detail=str(exc),
            code="daily_token_limit",
            request_id=getattr(request.state, "request_id", "unknown"),
        )

    @app.exception_handler(Exception)
    async def unhandled_handler(request: Request, exc: Exception) -> JSONResponse:
        structlog.get_logger().exception("unhandled_error", error_type=type(exc).__name__)
        return problem(
            status=500,
            title="Internal Server Error",
            detail="An unexpected error occurred.",
            code="internal_error",
            request_id=getattr(request.state, "request_id", "unknown"),
        )
