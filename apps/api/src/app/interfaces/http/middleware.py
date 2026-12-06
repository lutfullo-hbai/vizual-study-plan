import uuid
from collections.abc import Awaitable, Callable

import structlog
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from app.domain.exceptions.catalog import CatalogNotFoundError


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
            "request_id": request_id,
        },
    )


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(CatalogNotFoundError)
    async def not_found_handler(request: Request, exc: CatalogNotFoundError) -> JSONResponse:
        return problem(
            status=404,
            title="Resource not found",
            detail=str(exc),
            request_id=getattr(request.state, "request_id", "unknown"),
        )

    @app.exception_handler(Exception)
    async def unhandled_handler(request: Request, exc: Exception) -> JSONResponse:
        structlog.get_logger().exception("unhandled_error", error_type=type(exc).__name__)
        return problem(
            status=500,
            title="Internal Server Error",
            detail="An unexpected error occurred.",
            request_id=getattr(request.state, "request_id", "unknown"),
        )
