"""Standalone CLI verification tool for GovSchemes database connectivity and schema inspection."""

import json
import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.config import get_settings
from app.core.logging import setup_logging
from app.services.database_health import DatabaseHealthService


def main():
    setup_logging()
    settings = get_settings()

    print("=" * 70)
    print("GovSchemes AI Agent — Database Connectivity & Schema Inspector")
    print("=" * 70)
    print(f"Target DB URI: {settings.safe_database_uri}")
    print(f"Database Name: {settings.POSTGRES_DB}")
    print(f"Server Host:   {settings.POSTGRES_SERVER}:{settings.POSTGRES_PORT}")
    print(f"Username:      {settings.POSTGRES_USER}")
    print("-" * 70)

    service = DatabaseHealthService()
    result = service.check_health()

    print(f"Connection Status: {'SUCCESS' if result.connected else 'FAILED'}")
    print(f"Health Status:     {result.status.upper()}")
    print(f"Message:           {result.message}")

    if result.response_time_ms is not None:
        print(f"Latency:           {result.response_time_ms} ms")

    if result.details:
        print("\nInspection Details:")
        print(json.dumps(result.details, indent=2))

    print("=" * 70)
    if not result.connected:
        print("ACTION REQUIRED: Ensure PostgreSQL is running and .env contains valid credentials.")
        sys.exit(1)
    elif not result.schema_verified:
        print("NOTICE: Connection succeeded but schema discrepancies exist (see details above).")
        sys.exit(0)
    else:
        print("ALL CHECKS PASSED: Database connected and verified safely.")
        sys.exit(0)


if __name__ == "__main__":
    main()
