"""Application settings loaded from environment variables / api/.env."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

API_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=API_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # SecretStr keeps the password out of reprs, logs and tracebacks.
    database_url: SecretStr | None = None

    max_upload_mb: int = Field(default=20, ge=1, le=100)
    max_pdf_pages: int = Field(default=30, ge=1, le=500)

    # Phase 1 has no auth: only loopback clients are allowed unless overridden.
    allow_remote_access: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
