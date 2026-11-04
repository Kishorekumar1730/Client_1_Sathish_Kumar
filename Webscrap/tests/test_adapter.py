"""Unit tests for SchemeDatabaseAdapter and Zero-Database-Mutation Guarantee."""

import pytest

from app.agent.adapter import (
    EXPECTED_SCHEMES_COLUMNS,
    DatabaseWriteBlockedError,
    SchemeDatabaseAdapter,
)
from app.schemas.agent import CandidateScheme, LifecycleStatusEnum, SchemeTypeEnum


@pytest.fixture
def adapter():
    return SchemeDatabaseAdapter(allow_writes=False)


def test_transform_candidate_to_30_columns(adapter):
    candidate = CandidateScheme(
        title="PM Surya Ghar Solar Scheme",
        description="Rooftop solar electricity subsidy for households.",
        scheme_type=SchemeTypeEnum.SUBSIDY,
        department="Ministry of New and Renewable Energy",
        source_url="https://pmsuryaghar.gov.in/guidelines",
        lifecycle_status=LifecycleStatusEnum.ACTIVE,
        benefits=["Up to INR 78,000 capital subsidy"],
        state_applicability="All India",
    )

    row, _warnings = adapter.transform_candidate_to_row(candidate)
    assert row["title"] == "PM Surya Ghar Solar Scheme"
    assert row["type"] == "scheme"
    assert row["is_active"] is True
    assert row["state_applicability"] == "All India"
    assert row["benefits"] == ["Up to INR 78,000 capital subsidy"]


def test_title_truncation_warning(adapter):
    long_title = "A" * 300
    candidate = CandidateScheme(
        title=long_title,
        description="Description of long title scheme.",
        scheme_type=SchemeTypeEnum.GRANT,
        source_url="https://myscheme.gov.in/long",
    )
    row, warnings = adapter.transform_candidate_to_row(candidate)
    assert len(row["title"]) == 255
    assert any("truncated" in w.lower() for w in warnings)


def test_strict_zero_mutation_guarantee(adapter):
    candidate = CandidateScheme(
        title="Test Scheme",
        description="Description for zero mutation test.",
        scheme_type=SchemeTypeEnum.GRANT,
        source_url="https://myscheme.gov.in/test",
    )
    # Dry run simulation succeeds
    sim = adapter.simulate_insert(candidate)
    assert sim["status"] == "dry_run_success"
    assert sim["database_mutation_prevented"] is True

    # Actual persist attempt MUST be blocked
    with pytest.raises(DatabaseWriteBlockedError) as exc_info:
        adapter.persist_candidate(candidate, session=None)
    assert "Strict Zero-Database Mutation Guarantee is active" in str(exc_info.value)


def test_schema_compatibility_check(adapter):
    is_compat, missing, _extra = adapter.validate_schema_compatibility(EXPECTED_SCHEMES_COLUMNS)
    assert is_compat is True
    assert len(missing) == 0

    incomplete_cols = ["id", "title", "description"]
    is_compat2, missing2, _extra2 = adapter.validate_schema_compatibility(incomplete_cols)
    assert is_compat2 is False
    assert len(missing2) > 0

