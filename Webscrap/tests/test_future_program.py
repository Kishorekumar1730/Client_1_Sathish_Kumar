"""Unit tests for Future-Program Policy and Lifecycle Status separation (Section 4 & 9.2)."""

import pytest

from app.agent.validator import DeterministicSchemeValidator
from app.schemas.agent import (
    CandidateScheme,
    LifecycleStatusEnum,
    ProgramMechanismTypeEnum,
    SchemeTypeEnum,
    ValidationStatusEnum,
)


@pytest.fixture
def validator():
    return DeterministicSchemeValidator()


def test_proposed_cannot_have_application_portal(validator):
    scheme = CandidateScheme(
        title="Proposed National Solar Credit Initiative",
        description="Draft proposal under public consultation for future rooftop credits.",
        scheme_type=SchemeTypeEnum.SUBSIDY,
        lifecycle_status=LifecycleStatusEnum.PROPOSED,
        official_application_url="https://apply.solar-draft.gov.in",
        source_url="https://mnre.gov.in/draft",
    )
    report = validator.validate_scheme(scheme)
    assert report.validation_status in (ValidationStatusEnum.INVALID, ValidationStatusEnum.REQUIRES_REVIEW)
    assert report.contradictions_found is True
    assert any("proposed" in i.message.lower() for i in report.issues)


def test_upcoming_requires_date_evidence(validator):
    # Upcoming with no date hint in evidence triggers warning
    scheme_no_date = CandidateScheme(
        title="Upcoming Electric Vehicle Grant",
        description="Scheme to be launched sometime soon with no confirmed date.",
        scheme_type=SchemeTypeEnum.GRANT,
        lifecycle_status=LifecycleStatusEnum.UPCOMING_CONFIRMED,
        source_url="https://heavyindustry.gov.in/ev",
        evidence_excerpts=["The ministry announced an electric vehicle scheme."],
    )
    report = validator.validate_scheme(scheme_no_date)
    assert any("upcoming" in i.message.lower() for i in report.issues)

    # Upcoming with explicit launch date evidence passes
    scheme_with_date = CandidateScheme(
        title="Upcoming Electric Vehicle Grant Phase 3",
        description="Scheme effective from November 2026 for commercial two-wheelers.",
        scheme_type=SchemeTypeEnum.GRANT,
        lifecycle_status=LifecycleStatusEnum.UPCOMING_CONFIRMED,
        source_url="https://heavyindustry.gov.in/ev",
        evidence_excerpts=["Official launch starting from 15 November 2026."],
    )
    report2 = validator.validate_scheme(scheme_with_date)
    upcoming_issues = [i for i in report2.issues if i.field == "lifecycle_status"]
    assert len(upcoming_issues) == 0


def test_status_unknown_never_defaults_to_active(validator):
    scheme = CandidateScheme(
        title="Old Agricultural Irrigation Scheme",
        description="General scheme text with unknown current operational status.",
        scheme_type=SchemeTypeEnum.SUBSIDY,
        lifecycle_status=LifecycleStatusEnum.STATUS_UNKNOWN,
        source_url="https://agricoop.gov.in/scheme",
        evidence_excerpts=["Historical guideline for irrigation subsidies."],
    )
    report = validator.validate_scheme(scheme)
    # Must flag info note that status is unknown and cannot default to active
    assert any("unknown" in i.message.lower() for i in report.issues)
    assert scheme.lifecycle_status == LifecycleStatusEnum.STATUS_UNKNOWN


def test_mechanism_loan_contradiction(validator):
    scheme = CandidateScheme(
        title="Post-Matric Education Fellowship",
        description="Full cash fellowship for doctoral research students.",
        scheme_type=SchemeTypeEnum.SCHOLARSHIP,
        mechanism_type=ProgramMechanismTypeEnum.SCHOLARSHIP,
        max_loan_amount=50000.0,
        source_url="https://scholarships.gov.in/fellowship",
        evidence_excerpts=["Monthly research fellowship awarded to meritorious scholars."],
    )
    report = validator.validate_scheme(scheme)
    assert report.validation_status == ValidationStatusEnum.INVALID
    assert report.contradictions_found is True

