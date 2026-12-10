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
    llm_api_key: SecretStr | None = None
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = "gpt-4o-mini"
    llm_embedding_model: str = "text-embedding-3-small"
    llm_timeout_seconds: float = Field(default=30.0, gt=0)
    llm_max_retries: int = Field(default=2, ge=0, le=5)
    llm_daily_token_limit: int = Field(default=200_000, ge=0)

    @model_validator(mode="after")
    def validate_jwt_secret(self) -> "Settings":
        if self.app_env in {"production", "prod"}:
            secret = self.jwt_secret.get_secret_value()
            if secret == _DEVELOPMENT_JWT_SECRET:
                raise ValueError("JWT_SECRET must be unique in production")
            if self.llm_api_key is None or not self.llm_api_key.get_secret_value():
                raise ValueError("LLM_API_KEY must be configured in production")
        return self

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


# Pydantic Settings loads this required value from the environment.
settings = Settings()  # type: ignore[call-arg]
