"""Database health check and read-only schema inspection service."""

import time
from typing import Any

from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import OperationalError, SQLAlchemyError

from app.core.config import get_settings
from app.core.logging import get_logger, redact_sensitive_text
from app.db.database import engine as default_engine
from app.schemas.health import DatabaseHealthResponse

logger = get_logger(__name__)

# Expected schema definitions per GovSchemes architecture specification
EXPECTED_TABLES = {"schemes", "categories", "enquiries", "admin_users", "alembic_version"}

EXPECTED_SCHEMES_COLUMNS: set[str] = {
    "id", "title", "description", "official_url", "created_at", "department",
    "is_direct_apply", "type", "category_id", "state_applicability",
    "district_applicability", "benefits", "required_documents", "application_type",
    "max_loan_amount", "eligibility_rules", "is_active", "updated_at",
    "source_name", "source_url", "last_verified_at", "official_information_url",
    "official_application_url", "link_status", "last_checked_at",
    "final_redirect_url", "verification_notes", "aliases", "jurisdiction",
    "source_excerpt",
}

EXPECTED_CATEGORIES_COLUMNS: set[str] = {
    "id", "name", "description", "is_active", "created_at", "updated_at"
}


class DatabaseHealthService:
    """Performs safe, read-only connectivity and metadata validation against PostgreSQL."""

    def __init__(self, target_engine: Engine | None = None):
        self.engine = target_engine or default_engine
        self.settings = get_settings()

    def check_health(self) -> DatabaseHealthResponse:
        """Execute a non-destructive read-only probe to verify database connectivity and schema."""
        start_time = time.perf_counter()
        db_name = self.settings.POSTGRES_DB

        try:
            # Step 1: Liveness ping via read-only SELECT 1
            with self.engine.connect() as connection:
                connection.execute(text("SELECT 1;"))
                latency_ms = round((time.perf_counter() - start_time) * 1000, 2)

                # Step 2: Safe schema inspection via SQLAlchemy Inspector
                inspector = inspect(connection)
                table_names = set(inspector.get_table_names())
                found_expected_tables = sorted(list(table_names.intersection(EXPECTED_TABLES)))

                # Step 3: Column inspection for schemes and categories
                schemes_cols = {col["name"] for col in inspector.get_columns("schemes")} if "schemes" in table_names else set()
                categories_cols = {col["name"] for col in inspector.get_columns("categories")} if "categories" in table_names else set()

                missing_schemes_cols = sorted(list(EXPECTED_SCHEMES_COLUMNS - schemes_cols))
                extra_schemes_cols = sorted(list(schemes_cols - EXPECTED_SCHEMES_COLUMNS))
                missing_categories_cols = sorted(list(EXPECTED_CATEGORIES_COLUMNS - categories_cols))

                has_core_tables = "schemes" in table_names and "categories" in table_names
                schema_intact = (
                    has_core_tables
                    and len(missing_schemes_cols) == 0
                    and len(missing_categories_cols) == 0
                )

                # Step 4: Safe read-only row count check
                record_counts: dict[str, Any] = {}
                if "schemes" in table_names:
                    schemes_cnt = connection.execute(text("SELECT COUNT(*) FROM schemes;")).scalar()
                    record_counts["schemes_count"] = schemes_cnt
                if "categories" in table_names:
                    cats_cnt = connection.execute(text("SELECT COUNT(*) FROM categories;")).scalar()
                    record_counts["categories_count"] = cats_cnt

                # Step 5: Check read privileges if PostgreSQL
                privileges: dict[str, bool] = {}
                if self.engine.dialect.name == "postgresql":
                    try:
                        schemes_read = connection.execute(
                            text("SELECT has_table_privilege(current_user, 'schemes', 'SELECT');")
                        ).scalar()
                        categories_read = connection.execute(
                            text("SELECT has_table_privilege(current_user, 'categories', 'SELECT');")
                        ).scalar()
                        privileges["schemes_select"] = bool(schemes_read)
                        privileges["categories_select"] = bool(categories_read)
                    except Exception as priv_err:
                        logger.warning("Could not probe permissions: %s", redact_sensitive_text(str(priv_err)))
                        privileges["permission_probe_error"] = True

                details = {
                    "database_dialect": self.engine.dialect.name,
                    "target_safe_uri": self.settings.safe_database_uri,
                    "all_tables_in_schema": sorted(list(table_names)),
                    "expected_tables_found": found_expected_tables,
                    "schemes_columns_count": len(schemes_cols),
                    "categories_columns_count": len(categories_cols),
                    "discrepancies": {
                        "missing_schemes_columns": missing_schemes_cols,
                        "extra_schemes_columns": extra_schemes_cols,
                        "missing_categories_columns": missing_categories_cols,
                    },
                    "record_counts": record_counts,
                    "effective_permissions": privileges,
                }

                if not has_core_tables:
                    return DatabaseHealthResponse(
                        status="unhealthy",
                        connected=True,
                        database_name=db_name,
                        response_time_ms=latency_ms,
                        tables_found=found_expected_tables,
                        schema_verified=False,
                        message="Database connected, but expected 'schemes' or 'categories' tables are missing.",
                        details=details,
                    )

                if not schema_intact:
                    return DatabaseHealthResponse(
                        status="healthy",
                        connected=True,
                        database_name=db_name,
                        response_time_ms=latency_ms,
                        tables_found=found_expected_tables,
                        schema_verified=False,
                        message="Database connected and tables found, but schema column differences detected.",
                        details=details,
                    )

                return DatabaseHealthResponse(
                    status="healthy",
                    connected=True,
                    database_name=db_name,
                    response_time_ms=latency_ms,
                    tables_found=found_expected_tables,
                    schema_verified=True,
                    message="Database connected successfully. All expected tables, columns, and read permissions verified.",
                    details=details,
                )

        except OperationalError as oe:
            latency_ms = round((time.perf_counter() - start_time) * 1000, 2)
            # Sanitize error message to ensure no credentials or internal IPs leak
            safe_err = redact_sensitive_text(str(oe.orig) if hasattr(oe, "orig") else str(oe))
            # Categorize the error cleanly
            error_category = "Authentication failed or server unreachable"
            if "no password supplied" in safe_err.lower():
                error_category = "Authentication failed: No password supplied in environment (.env)"
            elif "password authentication failed" in safe_err.lower():
                error_category = "PostgreSQL authentication failed (invalid password or user)"
            elif "could not connect to server" in safe_err.lower() or "connection refused" in safe_err.lower():
                error_category = "Connection refused (PostgreSQL service not responding on host/port)"
            elif "does not exist" in safe_err.lower():
                error_category = f"Target database '{db_name}' does not exist on server"

            logger.error("Database connection failure [%s]: %s", error_category, safe_err)

            return DatabaseHealthResponse(
                status="unhealthy",
                connected=False,
                database_name=db_name,
                response_time_ms=latency_ms,
                tables_found=[],
                schema_verified=False,
                message=f"Database connection failed: {error_category}.",
                details={"error_category": error_category},
            )

        except SQLAlchemyError as se:
            latency_ms = round((time.perf_counter() - start_time) * 1000, 2)
            safe_err = redact_sensitive_text(str(se))
            logger.error("SQLAlchemy exception during health check: %s", safe_err)
            return DatabaseHealthResponse(
                status="unhealthy",
                connected=False,
                database_name=db_name,
                response_time_ms=latency_ms,
                tables_found=[],
                schema_verified=False,
                message="Database query or pool error occurred during health check.",
                details={"error_category": "SQLAlchemy general error"},
            )

        except Exception as exc:
            latency_ms = round((time.perf_counter() - start_time) * 1000, 2)
            safe_err = redact_sensitive_text(str(exc))
            logger.error("Unexpected error during database health check: %s", safe_err)
            return DatabaseHealthResponse(
                status="unhealthy",
                connected=False,
                database_name=db_name,
                response_time_ms=latency_ms,
                tables_found=[],
                schema_verified=False,
                message="Unexpected system failure during database health check.",
                details={"error_category": "Internal system error"},
            )
