"""Validated settings (fail-fast in production, dev-friendly defaults)."""

import os

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "AI Sentiment Dashboard"
    ENVIRONMENT: str = "development"
    DEBUG: bool = False
    LOG_LEVEL: str = "info"

    # API key protecting the analysis endpoints (the frontend injects it
    # server-side via its API proxy route). Production refuses to start
    # without a >= 32-char key.
    API_KEY: str = ""
    RATE_LIMIT_ENABLED: bool = True

    # Comma-separated or JSON-list origins. Explicit allowlist only --
    # this API has no cookies, so credentials are never allowed.
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    # SQLite locally; on Vercel use a Postgres DATABASE_URL (Neon/Supabase
    # free tiers work) -- see docs/deployment.md. Bare postgresql:// URLs
    # from providers are normalised to the asyncpg driver below.
    DATABASE_URL: str = "sqlite+aiosqlite:///./sentiment.db"

    # OpenRouter (OpenAI-compatible). Default routes free models;
    # OPENROUTER_MODEL accepts ANY OpenRouter model id, incl. `:free`
    # variants, and can be switched at runtime via PUT /api/config/llm/model.
    OPENROUTER_API_KEY: str = ""
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"
    OPENROUTER_MODEL: str = "openrouter/free"

    BATCH_SIZE: int = 10  # LLM batch chunk size (was defined but unused)
    MAX_COMMENTS_PER_REQUEST: int = 100

    @model_validator(mode="after")
    def _normalise_and_validate(self):
        if self.DATABASE_URL.startswith("postgresql://"):
            self.DATABASE_URL = "postgresql+asyncpg://" + self.DATABASE_URL[len("postgresql://") :]
        # Vercel functions have a read-only FS except /tmp.
        if os.environ.get("VERCEL") and self.DATABASE_URL == "sqlite+aiosqlite:///./sentiment.db":
            self.DATABASE_URL = "sqlite+aiosqlite:////tmp/sentiment.db"
        if self.ENVIRONMENT == "production" and len(self.API_KEY) < 32:
            raise ValueError("API_KEY must be set (>=32 chars) when ENVIRONMENT=production")
        if self.BATCH_SIZE < 1:
            raise ValueError("BATCH_SIZE must be >= 1")
        return self

    def allowed_origins(self) -> list[str]:
        raw = self.ALLOWED_ORIGINS.strip()
        if raw.startswith("["):
            import json

            try:
                parsed = json.loads(raw)
                return [str(x) for x in parsed]
            except Exception:  # noqa: S110 - fall through to CSV parsing
                pass
        return [o.strip() for o in raw.split(",") if o.strip()]


settings = Settings()
