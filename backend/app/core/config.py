import os
from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    APP_NAME: str = "TransitIQ API"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    SECRET_KEY: str = "transitiq-local-dev-secret-key-change-in-production-2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    DATABASE_URL: str = "sqlite:///./transitiq.db"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    OSRM_BASE_URL: str = "https://router.project-osrm.org"
    OSRM_TIMEOUT_SECONDS: float = 8.0

    PETROL_API_KEY: str = ""
    PETROL_API_URL: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> List[str]:
        origins = [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]
        return origins or ["http://localhost:5173"]


@lru_cache()
def get_settings() -> Settings:
    settings = Settings()
    if settings.ENVIRONMENT.lower() == "production" and "change-in-production" in settings.SECRET_KEY:
        raise RuntimeError(
            "SECRET_KEY must be explicitly configured via environment variables in production."
        )
    return settings
