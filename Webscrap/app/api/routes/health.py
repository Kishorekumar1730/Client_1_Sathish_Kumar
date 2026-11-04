"""Health diagnostic API endpoints."""

from fastapi import APIRouter, Response, status

from app.core.config import get_settings
from app.schemas.health import DatabaseHealthResponse, HealthResponse
from app.services.database_health import DatabaseHealthService

router = APIRouter(tags=["Health & Diagnostics"])


@router.get("/health", response_model=HealthResponse, summary="API Service Liveness")
def get_service_health() -> HealthResponse:
    """Return application operational status, name, and version."""
    settings = get_settings()
    return HealthResponse(
        status="healthy",
        service=settings.APP_NAME,
        version=settings.APP_VERSION,
    )


@router.get(
    "/health/database",
    response_model=DatabaseHealthResponse,
    summary="Safe Database Connectivity & Schema Probe",
)
def get_database_health(response: Response) -> DatabaseHealthResponse:
    """Perform a read-only probe against the configured PostgreSQL database.

    Verifies connection liveness, detects expected tables (schemes, categories),
    and validates column schema against architectural baseline without mutating data.
    """
    health_service = DatabaseHealthService()
    result = health_service.check_health()

    if not result.connected:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return result
