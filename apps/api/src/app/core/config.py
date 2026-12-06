from pathlib import Path

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_DEVELOPMENT_JWT_SECRET = "local-development-key-not-for-production"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    log_level: str = "INFO"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: str = "http://localhost:3000"
    database_url: str = "postgresql+asyncpg://visual_academy:change-me@postgres:5432/visual_academy"
    redis_url: str = "redis://redis:6379/0"
    content_dir: Path = Path("/content")
    jwt_secret: SecretStr = Field(min_length=32)
    access_token_minutes: int = 15
    refresh_token_days: int = 14

    @model_validator(mode="after")
    def validate_jwt_secret(self) -> "Settings":
        if self.app_env in {"production", "prod"}:
            secret = self.jwt_secret.get_secret_value()
            if secret == _DEVELOPMENT_JWT_SECRET:
                raise ValueError(
                    "JWT_SECRET must be unique in production"
                )
        return self

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


# Pydantic Settings loads this required value from the environment.
settings = Settings()  # type: ignore[call-arg]
