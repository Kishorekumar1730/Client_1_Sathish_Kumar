"""Tests for API health routes and status codes."""

from unittest.mock import patch

from fastapi import status

from app.schemas.health import DatabaseHealthResponse


def test_get_health(client):
    """Verify /health returns 200 and expected service info."""
    response = client.get("/health")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "GovSchemes AI Agent"
    assert data["version"] == "1.0.0"
    assert "timestamp" in data


def test_get_api_v1_health(client):
    """Verify /api/v1/health also returns 200."""
    response = client.get("/api/v1/health")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "healthy"


def test_get_database_health_failure_handling(client):
    """Verify /health/database returns 503 when database is unreachable, with no secret leaks."""
    with patch("app.services.database_health.DatabaseHealthService.check_health") as mock_check:
        mock_check.return_value = DatabaseHealthResponse(
            status="unhealthy",
            connected=False,
            database_name="govschemes",
            response_time_ms=12.5,
            tables_found=[],
            schema_verified=False,
            message="Database connection failed: Connection refused (PostgreSQL service not responding on host/port).",
            details={"error_category": "Connection refused"},
        )

        response = client.get("/health/database")
        assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
        data = response.json()
        assert data["connected"] is False
        assert data["status"] == "unhealthy"
        assert "govschemes" == data["database_name"]
        # Ensure message is sanitized
        assert "password" not in data["message"].lower() or "authentication" in data["message"].lower()
