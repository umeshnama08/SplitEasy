"""App settings, similar to Laravel's config/ files reading from .env."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/.env, found relative to this file so it works from any directory.
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    # BaseSettings fills each field from the environment variable of the same name
    # (case-insensitive) and converts it to the type written after the colon.
    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")

    # No default means required: the app refuses to start if it is missing.
    database_url: str
    jwt_secret: str
    jwt_expire_minutes: int = 60


# Created once when first imported; other files import this same object.
settings = Settings()
