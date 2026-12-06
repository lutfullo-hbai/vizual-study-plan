from fastapi import FastAPI

from app.interfaces.http.routers import auth, catalog, health, roadmap, users


def register_routers(app: FastAPI) -> None:
    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(catalog.router)
    app.include_router(roadmap.router)
    app.include_router(users.router)
