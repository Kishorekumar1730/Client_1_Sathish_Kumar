"""Health check response models."""

from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """System liveness response schema."""

    status: str = Field(default="healthy", description="Application operational status")
    service: str = Field(default="govschemes-agent", description="Service identifier")
    version: str = Field(default="1.0.0", description="Backend service version")
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        description="UTC response timestamp",
    )


class DatabaseHealthResponse(BaseModel):
    """Database connectivity and schema verification response schema.

    Guarantees zero exposure of credentials, database URLs, passwords, or raw traceback.
    """

    status: str = Field(description="'healthy' when verified, 'unhealthy' or 'unverified' otherwise")
    connected: bool = Field(description="True if database socket and handshake succeeded")
    database_name: str = Field(description="Logical database name")
    response_time_ms: float | None = Field(default=None, description="Query execution round-trip latency in ms")
    tables_found: list[str] = Field(default_factory=list, description="List of recognized GovSchemes tables")
    schema_verified: bool = Field(default=False, description="True if required tables and columns match documentation")
    message: str = Field(description="Human-readable safe status summary")
    details: dict[str, Any] | None = Field(default=None, description="Safe diagnostics (table metadata, counts)")
