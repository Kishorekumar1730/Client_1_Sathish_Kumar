"""Application configuration and environment settings."""

import re
import urllib.parse
from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
        populate_by_name=True,
    )

    # Project & Application Information
    PROJECT_NAME: str = Field(default="GovSchemes & Loans API", description="Project Name")
    API_V1_STR: str = Field(default="/api/v1", description="API V1 route prefix")
    APP_NAME: str = Field(default="GovSchemes AI Agent", description="Application Name")
    APP_VERSION: str = Field(default="1.0.0", description="Application Version")
    ENVIRONMENT: str = Field(default="development", description="Runtime environment")
    LOG_LEVEL: str = Field(default="INFO", description="Log level: DEBUG, INFO, WARNING, ERROR")
    HOST: str = Field(default="0.0.0.0", description="Host to bind HTTP server")
    PORT: int = Field(default=8000, description="Port to bind HTTP server")

    # Security & CORS
    BACKEND_CORS_ORIGINS: str = Field(
        default="http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000",
        description="Allowed CORS origins comma-separated",
    )
    SECRET_KEY: str = Field(
        default="super-secret-key-for-mvp-only-change-in-prod",
        description="JWT secret encryption key",
    )
    ALGORITHM: str = Field(default="HS256", description="JWT signing algorithm")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=60 * 24 * 7,
        description="JWT token expiry in minutes (7 days)",
    )

    # PostgreSQL Database Connection Parameters
    POSTGRES_SERVER: str = Field(default="localhost", alias="POSTGRES_HOST", description="Database host")
    POSTGRES_PORT: int = Field(default=5432, description="Database port")
    POSTGRES_DB: str = Field(default="govschemes", alias="POSTGRES_DATABASE", description="Database name")
    POSTGRES_USER: str = Field(default="postgres", description="Database username")
    POSTGRES_PASSWORD: SecretStr | None = Field(default=None, description="Database password")

    # Optional Direct Database URL override (stored as SecretStr to mask raw credentials in repr)
    DATABASE_URL_OVERRIDE: SecretStr | None = Field(
        default=None,
        alias="DATABASE_URL",
        description="Direct database URI override (e.g. postgresql+psycopg2://user:pass@host:port/db)",
    )

    # Database Connection Pool Settings (conservative defaults per architecture specification)
    DB_POOL_SIZE: int = Field(default=5, ge=1, le=20, description="Maximum persistent pool connections")
    DB_MAX_OVERFLOW: int = Field(default=5, ge=0, le=20, description="Maximum temporary overflow connections")
    DB_POOL_TIMEOUT: int = Field(default=10, ge=1, le=60, description="Pool connection acquisition timeout in seconds")
    DB_POOL_RECYCLE: int = Field(default=1800, ge=60, description="Connection recycle interval in seconds")

    # Phase 2A: AI Agent & LLM Configuration (Google Gemini & Secondary Providers)
    GEMINI_API_KEY: SecretStr | None = Field(default=None, description="Google Gemini API key for scheme extraction")
    GEMINI_MODEL: str = Field(default="gemini-3.1-flash-lite", description="Gemini model identifier (e.g. gemini-3.1-flash-lite, gemini-2.5-flash)")
    OPENAI_API_KEY: SecretStr | None = Field(default=None, description="Optional OpenAI API key for scheme extraction")
    OPENAI_MODEL: str = Field(default="gpt-4o-mini", description="OpenAI model identifier (not hardcoded)")
    LLM_PROVIDER: str = Field(default="auto", description="LLM provider: 'gemini', 'mock', 'openai', or 'auto'")

    # Phase 2A: Safe Web Fetching & Crawler Limits
    FETCH_TIMEOUT_SECONDS: float = Field(default=15.0, ge=1.0, le=60.0, description="HTTP connection and read timeout")
    FETCH_MAX_RETRIES: int = Field(default=3, ge=0, le=5, description="Max retry attempts with exponential backoff")
    FETCH_BACKOFF_FACTOR: float = Field(default=0.5, ge=0.1, le=5.0, description="Exponential backoff factor in seconds")
    MAX_FETCH_SIZE_BYTES: int = Field(default=5 * 1024 * 1024, description="Max allowed response size (5MB)")
    MAX_REDIRECTS: int = Field(default=5, ge=0, le=10, description="Maximum allowed HTTP redirects")
    PER_DOMAIN_RATE_LIMIT_DELAY: float = Field(default=1.0, ge=0.0, le=10.0, description="Minimum delay between requests to same domain (seconds)")
    USER_AGENT: str = Field(
        default="GovSchemesAI-Agent/1.0 (+https://govschemes.org.in; welfare indexer)",
        description="HTTP User-Agent header",
    )
    ROBOTS_TXT_ENABLED: bool = Field(default=True, description="Enforce robots.txt policy checks")

    # Autonomous 24/7 Background Scheduler Settings
    SCHEDULER_AUTO_START: bool = Field(
        default=False,
        description="Whether to automatically start 24/7 background scheduler on application startup",
    )
    SCHEDULER_POLL_INTERVAL_SECONDS: int = Field(
        default=60,
        ge=5,
        description="Autonomous scheduler cadence polling interval in seconds",
    )

    @property
    def DATABASE_URL(self) -> str:
        """Construct the canonical database connection URI.

        Safe against credential leakage in repr because it is a property method.
        """
        if self.DATABASE_URL_OVERRIDE:
            return self.DATABASE_URL_OVERRIDE.get_secret_value()

        if self.POSTGRES_SERVER == "sqlite":
            return "sqlite:///./test.db"

        password = ""
        if self.POSTGRES_PASSWORD:
            password = urllib.parse.quote_plus(self.POSTGRES_PASSWORD.get_secret_value())

        user = urllib.parse.quote_plus(self.POSTGRES_USER) if self.POSTGRES_USER else ""
        if user and password:
            auth_segment = f"{user}:{password}@"
        elif user:
            auth_segment = f"{user}@"
        else:
            auth_segment = ""

        return f"postgresql+psycopg2://{auth_segment}{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    @property
    def sqlalchemy_database_uri(self) -> str:
        """Alias property matching sqlalchemy_database_uri convention."""
        return self.DATABASE_URL

    @property
    def safe_database_uri(self) -> str:
        """Return a sanitized version of the database URI with passwords redacted.

        Safe to output in logs, telemetry, and health check diagnostics.
        """
        raw_uri = self.DATABASE_URL
        return re.sub(r":([^@/]*)@", r":***@", raw_uri)


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings singleton."""
    return Settings()


settings = get_settings()
