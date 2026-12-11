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

    # Phase 2 question generation (see docs/decisions/llm-provider.md).
    gemini_api_key: SecretStr | None = None
    gemini_model: str = "gemini-flash-lite-latest"
    llm_timeout_seconds: float = Field(default=30.0, gt=0)
    llm_max_output_tokens: int = Field(default=2048, ge=1)
    llm_monthly_budget_usd: float = Field(default=5.0, gt=0)
    llm_usage_file: Path = Field(default=API_DIR / ".llm_usage.json")


@lru_cache
def get_settings() -> Settings:
    return Settings()
