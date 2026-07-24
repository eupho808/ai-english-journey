"""Application configuration."""

from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = Field(default="development", pattern=r"^(development|testing|production)$")
    app_name: str = "aej"
    secret_key: str = Field(min_length=32)
    access_token_expire_minutes: int = Field(default=15, ge=1)
    refresh_token_expire_days: int = Field(default=30, ge=1)
    database_url: str
    redis_url: str = "redis://localhost:6379/0"
    log_level: str = Field(default="INFO", pattern=r"^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$")

    @field_validator("app_env", mode="before")
    @classmethod
    def _normalize_env(cls, value: str) -> str:
        """Normalize environment name."""
        return str(value).lower()

    @field_validator("log_level", mode="before")
    @classmethod
    def _normalize_log_level(cls, value: str) -> str:
        """Normalize log level to uppercase."""
        return str(value).upper()

    @property
    def is_development(self) -> bool:
        """Return True if running in development mode."""
        return self.app_env == "development"

    @property
    def is_testing(self) -> bool:
        """Return True if running in testing mode."""
        return self.app_env == "testing"

    @property
    def is_production(self) -> bool:
        """Return True if running in production mode."""
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()


settings = get_settings()
