from typing import Any
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    PROJECT_NAME: str = "Smart Classroom Attendance System"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # Environment
    ENVIRONMENT: str = Field(default="development", description="development | testing | production")
    DEBUG: bool = Field(default=True)
    LOG_LEVEL: str = Field(default="INFO")

    # Database URLs
    # Async database URL (for FastAPI / AsyncPG)
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/smart_classroom_attendance"
    )
    # Sync database URL (for Alembic migrations)
    SYNC_DATABASE_URL: str | None = Field(default=None)

    @field_validator("SYNC_DATABASE_URL", mode="before")
    @classmethod
    def assemble_sync_db_url(cls, v: str | None, info: Any) -> str:
        if isinstance(v, str) and v.strip():
            return v
        db_url = info.data.get("DATABASE_URL", "")
        if db_url.startswith("postgresql+asyncpg://"):
            return db_url.replace("postgresql+asyncpg://", "postgresql+psycopg://")
        if db_url.startswith("sqlite+aiosqlite://"):
            return db_url.replace("sqlite+aiosqlite://", "sqlite://")
        return db_url

    # JWT Configuration Placeholders
    JWT_SECRET_KEY: str = Field(
        default="DEV_SECRET_KEY_CHANGE_IN_PRODUCTION_MIN_32_CHARS_REQUIRED",
        min_length=32,
    )
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS Origins
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:5173"]

    # Face Recognition & Multi-Frame Parameters
    RECOGNITION_THRESHOLD: float = Field(
        default=0.65, description="Cosine similarity threshold for student recognition"
    )
    QUALITY_THRESHOLD: float = Field(
        default=80.0, description="Minimum quality score required for recognition"
    )
    CONFIRMATION_MATCHES: int = Field(
        default=5, description="Required matches within sliding window for confirmation"
    )
    WINDOW_SIZE: int = Field(
        default=10, description="Sliding window frame size for confirmation"
    )


settings = Settings()
