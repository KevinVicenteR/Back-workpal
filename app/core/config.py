from pathlib import Path

from pydantic import AliasChoices, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    AUTH_SECRET_KEY: SecretStr = Field(
        min_length=32, validation_alias=AliasChoices("AUTH_SECRET_KEY", "SECRET_KEY")
    )
    AUTH_ALGORITHM: str = Field(
        default="HS256", validation_alias=AliasChoices("AUTH_ALGORITHM", "ALGORITHM")
    )
    AUTH_TOKEN_EXPIRE_MINUTES: int = Field(
        default=30, validation_alias=AliasChoices("AUTH_TOKEN_EXPIRE_MINUTES", "ACCESS_TOKEN_EXPIRE_MINUTES")
    )
    AUTH_COOKIE_NAME: str = "workpal_session"
    AUTH_COOKIE_SECURE: bool = True
    AUTH_COOKIE_HTTPONLY: bool = True
    AUTH_COOKIE_SAMESITE: str = "lax"
    SQLITE_DB_PATH: str = ".blog.db"
    API_KEY_HEADER_NAME: str = "X-API-Key"
    API_KEY_VALUE: str = ""
    CORS_ALLOW_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()

# Export constants expected by the rest of the app modules.
AUTH_SECRET_KEY = settings.AUTH_SECRET_KEY.get_secret_value()
AUTH_JWT_ALGORITHM = settings.AUTH_ALGORITHM
AUTH_TOKEN_EXPIRE_MINUTES = settings.AUTH_TOKEN_EXPIRE_MINUTES
AUTH_COOKIE_NAME = settings.AUTH_COOKIE_NAME
AUTH_COOKIE_SECURE = settings.AUTH_COOKIE_SECURE
AUTH_COOKIE_HTTPONLY = settings.AUTH_COOKIE_HTTPONLY
AUTH_COOKIE_SAMESITE = settings.AUTH_COOKIE_SAMESITE
API_KEY_HEADER_NAME = settings.API_KEY_HEADER_NAME
API_KEY_VALUE = settings.API_KEY_VALUE

SQLITE_DB_PATH = Path(settings.SQLITE_DB_PATH)
DATABASE_URL = f"sqlite:///{SQLITE_DB_PATH}"