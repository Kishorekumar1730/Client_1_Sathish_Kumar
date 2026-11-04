"""Tests for configuration parsing, SecretStr security, and URL sanitization."""

from pydantic import SecretStr

from app.core.config import Settings


def test_settings_defaults():
    """Verify default configuration settings."""
    settings = Settings(
        POSTGRES_SERVER="localhost",
        POSTGRES_PORT=5432,
        POSTGRES_DB="govschemes",
        POSTGRES_USER="postgres",
        POSTGRES_PASSWORD=SecretStr("mypassword123"),
    )
    assert settings.APP_NAME == "GovSchemes AI Agent"
    assert settings.POSTGRES_PORT == 5432
    assert settings.POSTGRES_DB == "govschemes"
    assert settings.POSTGRES_USER == "postgres"
    assert settings.POSTGRES_PASSWORD.get_secret_value() == "mypassword123"


def test_password_redaction_in_repr():
    """Verify SecretStr never exposes the raw password in repr or str."""
    settings = Settings(
        POSTGRES_PASSWORD=SecretStr("super_secret_cleartext"),
    )
    settings_repr = repr(settings)
    assert "super_secret_cleartext" not in settings_repr
    assert "**********" in settings_repr or "******" in settings_repr or "SecretStr" in settings_repr


def test_safe_database_uri():
    """Verify safe_database_uri scrubs password completely."""
    settings = Settings(
        POSTGRES_SERVER="db.example.internal",
        POSTGRES_PORT=5432,
        POSTGRES_DB="govschemes",
        POSTGRES_USER="myuser",
        POSTGRES_PASSWORD=SecretStr("p@ssword!with#special"),
    )

    raw_uri = settings.sqlalchemy_database_uri
    assert "p%40ssword%21with%23special" in raw_uri

    safe_uri = settings.safe_database_uri
    assert "p@ssword" not in safe_uri
    assert "p%40ssword" not in safe_uri
    assert "postgresql+psycopg2://myuser:***@db.example.internal:5432/govschemes" == safe_uri


def test_database_url_override():
    """Verify DATABASE_URL override takes priority over individual fields."""
    override = "postgresql+psycopg2://custom_user:custom_pass@cluster.internal:5432/custom_db"
    settings = Settings(DATABASE_URL=override)

    assert settings.sqlalchemy_database_uri == override
    assert settings.safe_database_uri == "postgresql+psycopg2://custom_user:***@cluster.internal:5432/custom_db"


def test_conservative_connection_pool_bounds():
    """Verify pool sizes are within safe conservative ranges."""
    settings = Settings(DB_POOL_SIZE=5, DB_MAX_OVERFLOW=5)
    assert settings.DB_POOL_SIZE == 5
    assert settings.DB_MAX_OVERFLOW == 5
    assert settings.DB_POOL_TIMEOUT == 10
