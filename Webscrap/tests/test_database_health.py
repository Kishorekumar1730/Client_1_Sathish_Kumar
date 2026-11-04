"""Tests for DatabaseHealthService schema inspection and failure recovery."""

from unittest.mock import MagicMock

from sqlalchemy.exc import OperationalError

from app.services.database_health import DatabaseHealthService
from tests.conftest import test_engine


def test_database_health_service_with_test_db():
    """Verify health service accurately inspects tables and columns in test db."""
    service = DatabaseHealthService(target_engine=test_engine)
    result = service.check_health()

    assert result.connected is True
    assert result.status == "healthy"
    assert "schemes" in result.tables_found
    assert "categories" in result.tables_found
    assert result.schema_verified is True
    assert result.details["schemes_columns_count"] == 30
    assert result.details["categories_columns_count"] == 6
    assert len(result.details["discrepancies"]["missing_schemes_columns"]) == 0


def test_database_health_service_connection_refused():
    """Verify handling when database engine raises OperationalError."""
    mock_engine = MagicMock()
    mock_engine.connect.side_effect = OperationalError(
        "psycopg2.OperationalError: could not connect to server: Connection refused",
        params=None,
        orig=Exception("could not connect to server: Connection refused"),
    )

    service = DatabaseHealthService(target_engine=mock_engine)
    result = service.check_health()

    assert result.connected is False
    assert result.status == "unhealthy"
    assert "Connection refused" in result.message
    assert result.details["error_category"] == "Connection refused (PostgreSQL service not responding on host/port)"


def test_database_health_service_auth_failed():
    """Verify handling when password authentication fails."""
    mock_engine = MagicMock()
    mock_engine.connect.side_effect = OperationalError(
        "psycopg2.OperationalError: password authentication failed for user 'postgres'",
        params=None,
        orig=Exception("password authentication failed for user 'postgres'"),
    )

    service = DatabaseHealthService(target_engine=mock_engine)
    result = service.check_health()

    assert result.connected is False
    assert result.status == "unhealthy"
    assert "authentication failed" in result.message.lower()
    assert "password" not in result.message.lower() or "authentication" in result.message.lower()
