"""Database Contract Adapter & Schema Mapping Service for GovSchemes AI Agent.

Enforces physical alignment between candidate scheme output and the 30-column PostgreSQL schema.
CRITICAL MANDATE: Enforces Strict Zero-Database Mutation Guarantee (0 writes).
All database persistence is disabled by default; dry-run mapping validates compatibility without modifying data.
"""

from datetime import UTC, datetime
from typing import Any

from app.core.errors import DatabaseWriteBlockedError
from app.core.logging import get_logger
from app.schemas.agent import (
    CandidateScheme,
    LifecycleStatusEnum,
    SchemeTypeEnum,
)

logger = get_logger(__name__)

# Documented 30-column physical schema for schemes table
EXPECTED_SCHEMES_COLUMNS = [
    "id", "title", "description", "official_url", "created_at",
    "department", "is_direct_apply", "type", "category_id",
    "state_applicability", "district_applicability", "benefits",
    "required_documents", "application_type", "max_loan_amount",
    "eligibility_rules", "is_active", "updated_at", "source_name",
    "source_url", "last_verified_at", "official_information_url",
    "official_application_url", "link_status", "last_checked_at",
    "final_redirect_url", "verification_notes", "aliases",
    "jurisdiction", "source_excerpt"
]

# Documented 6-column physical schema for categories table
EXPECTED_CATEGORIES_COLUMNS = [
    "id", "name", "description", "is_active", "created_at", "updated_at"
]


class SchemeDatabaseAdapter:
    """Adapter bridging AI-extracted candidate schemes to the physical PostgreSQL database schema."""

    def __init__(self, allow_writes: bool = False):
        # Strict zero-database mutation guarantee
        self.allow_writes = allow_writes

    def transform_candidate_to_row(
        self, candidate: CandidateScheme, category_id_map: dict[str, int] | None = None
    ) -> tuple[dict[str, Any], list[str]]:
        """Transform a CandidateScheme into a dictionary strictly matching the 30-column schemes table.

        Returns (column_dict, validation_warnings).
        """
        warnings: list[str] = []

        # 1. Title handling (max 255 chars)
        title = candidate.title.strip()
        if len(title) > 255:
            warnings.append(f"Title truncated from {len(title)} to 255 characters for DB compatibility.")
            title = title[:255]

        # 2. Description (Text, required)
        description = candidate.description.strip()

        # 3. Department (max 255 chars)
        department = candidate.department[:255] if candidate.department else None

        # 4. URLs (max 500 chars)
        def _bound_url(u: str | None) -> str | None:
            if not u:
                return None
            return u[:500]

        source_url = _bound_url(candidate.source_url)
        info_url = _bound_url(candidate.official_information_url)
        app_url = _bound_url(candidate.official_application_url)
        official_url = app_url or info_url or source_url

        # 5. Type normalization ('scheme' or 'loan')
        db_type = "loan" if candidate.scheme_type in (SchemeTypeEnum.REPAYABLE_LOAN, SchemeTypeEnum.CREDIT_LINKED) else "scheme"

        # 6. Category ID lookup
        category_id = None
        if category_id_map and candidate.department:
            for cat_name, c_id in category_id_map.items():
                if cat_name.lower() in candidate.department.lower():
                    category_id = c_id
                    break

        # 7. Lifecycle status translation to is_active
        is_active = candidate.lifecycle_status == LifecycleStatusEnum.ACTIVE

        # 8. Jurisdiction & state applicability
        state_applicability = (candidate.state_applicability or "All India")[:100]
        district_applicability = candidate.district_applicability[:100] if candidate.district_applicability else None
        jurisdiction = (candidate.jurisdiction or "Central")[:100]

        now_utc = datetime.now(UTC)

        row_dict = {
            "title": title,
            "description": description,
            "official_url": official_url,
            "department": department,
            "is_direct_apply": bool(app_url and candidate.validation_status == "valid"),
            "type": db_type,
            "category_id": category_id,
            "state_applicability": state_applicability,
            "district_applicability": district_applicability,
            "benefits": candidate.benefits or [],
            "required_documents": candidate.required_documents or [],
            "application_type": candidate.application_type[:50] if candidate.application_type else "onsite_enquiry",
            "max_loan_amount": candidate.max_loan_amount,
            "eligibility_rules": candidate.eligibility_rules or {},
            "is_active": is_active,
            "source_name": "GovSchemes AI Discovery Agent",
            "source_url": source_url,
            "last_verified_at": now_utc if candidate.validation_status == "valid" else None,
            "official_information_url": info_url,
            "official_application_url": app_url,
            "link_status": "unverified",
            "last_checked_at": now_utc,
            "final_redirect_url": None,
            "verification_notes": f"Ingested via dry-run simulation. Extraction status: {candidate.extraction_status}.",
            "aliases": candidate.aliases or [],
            "jurisdiction": jurisdiction,
            "source_excerpt": candidate.source_excerpt,
        }

        return row_dict, warnings

    def validate_schema_compatibility(self, db_columns: list[str]) -> tuple[bool, list[str], list[str]]:
        """Compare database runtime columns against expected 30-column specification."""
        db_cols_set = set(c.lower() for c in db_columns)
        expected_set = set(EXPECTED_SCHEMES_COLUMNS)

        missing = sorted(list(expected_set - db_cols_set))
        extra = sorted(list(db_cols_set - expected_set))
        is_compatible = len(missing) == 0

        return is_compatible, missing, extra

    def simulate_insert(self, candidate: CandidateScheme) -> dict[str, Any]:
        """Perform dry-run transformation and return simulated mapped row without executing any DB operations."""
        row_dict, warnings = self.transform_candidate_to_row(candidate)
        return {
            "status": "dry_run_success",
            "database_mutation_prevented": True,
            "mapped_columns_count": len(row_dict),
            "simulated_row": row_dict,
            "warnings": warnings,
            "schema_contract_guarantee": "ZERO_MUTATION: No INSERT executed",
        }

    def persist_candidate(self, candidate: CandidateScheme, session: Any) -> dict[str, Any]:
        """Safety gate: Rejects any attempt to mutate database tables without explicit authorization."""
        if not self.allow_writes:
            raise DatabaseWriteBlockedError(
                "Database write blocked: Strict Zero-Database Mutation Guarantee is active. "
                "Data ingestion currently operates strictly in dry-run mode."
            )
        raise NotImplementedError("Production write pipeline is intentionally locked pending owner sign-off.")


# Global singleton adapter instance
default_database_adapter = SchemeDatabaseAdapter(allow_writes=False)
