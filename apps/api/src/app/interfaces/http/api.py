from fastapi import FastAPI

from app.interfaces.http.routers import catalog, health


def register_routers(app: FastAPI) -> None:
    app.include_router(health.router)
    app.include_router(catalog.router)
