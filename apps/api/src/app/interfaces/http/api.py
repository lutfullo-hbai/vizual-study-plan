from fastapi import FastAPI

from app.interfaces.http.routers import (
    admin,
    auth,
    catalog,
    glossary,
    health,
    labs,
    practice,
    progress,
    quiz,
    reviews,
    roadmap,
    tutor,
    users,
)


def register_routers(app: FastAPI) -> None:
    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(admin.router)
    app.include_router(catalog.router)
    app.include_router(glossary.router)
    app.include_router(labs.router)
    app.include_router(practice.router)
    app.include_router(progress.router)
    app.include_router(quiz.router)
    app.include_router(reviews.router)
    app.include_router(tutor.router)
    app.include_router(roadmap.router)
    app.include_router(users.router)
