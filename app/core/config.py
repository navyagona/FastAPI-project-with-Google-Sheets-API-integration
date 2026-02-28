from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    # Google Sheets
    GOOGLE_CREDENTIALS_FILE: str = "credentials/service_account.json"
    SPREADSHEET_ID: str = ""

    # App
    APP_TITLE: str = "FastAPI Google Sheets Integration"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "A REST API for CRUD operations on Google Sheets"
    DEBUG: bool = True

    # CORS
    ALLOWED_ORIGINS: list[str] = ["*"]

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache()
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
