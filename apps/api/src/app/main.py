from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.interfaces.http.api import register_routers
from app.interfaces.http.routers.health import router as health_router

app = FastAPI(title="Visual Academy API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_routers(app)
app.include_router(health_router, prefix="/api/v1")
