"""Tests for deterministic data validation: required fields, contradictions, numeric checks, and evidence grounding."""

from app.agent.validator import DeterministicSchemeValidator
from app.schemas.agent import (
    CandidateScheme,
    SchemeTypeEnum,
    ValidationIssueSeverity,
    ValidationStatusEnum,
)


def test_validator_passes_valid_scheme():
    """Verify well-formed scheme with evidence achieves VALID status."""
    validator = DeterministicSchemeValidator()
    scheme = CandidateScheme(
        title="Stand-Up India Scheme for SC, ST and Women",
        description="Facilitates bank loans between 10 lakh and 1 crore for greenfield enterprises.",
        scheme_type=SchemeTypeEnum.REPAYABLE_LOAN,
        department="Department of Financial Services",
        state_applicability="All India",
        benefits=["Composite bank loan between Rs. 10 lakh and Rs. 100 lakh"],
        eligibility_rules={"target_group": "SC/ST and Woman entrepreneurs"},
        required_documents=["Aadhaar", "Pan Card", "Project Report"],
        application_type="online_portal",
        max_loan_amount=10_000_000.0,
        official_information_url="https://standupmitra.in",
        official_application_url="https://standupmitra.in/apply",
        source_url="https://standupmitra.in",
        evidence_excerpts=["Stand-Up India Scheme facilitates bank loans between 10 lakh and 1 crore for SC, ST and Women entrepreneurs."],
        source_excerpt="Stand-Up India Scheme facilitates bank loans between 10 lakh and 1 crore for SC, ST and Women entrepreneurs.",
    )

    report = validator.validate_scheme(scheme)
    assert report.validation_status == ValidationStatusEnum.VALID
    assert report.contradictions_found is False
    assert report.has_grounded_evidence is True


def test_validator_detects_contradictory_loan_on_scholarship():
    """Verify scholarship with positive loan amount is flagged as contradictory and INVALID."""
    validator = DeterministicSchemeValidator()
    scheme = CandidateScheme(
        title="Post-Matric Scholarship Scheme",
        description="Educational grant covering full college tuition and living stipend.",
        scheme_type=SchemeTypeEnum.SCHOLARSHIP,
        benefits=["Full tuition fee reimbursement"],
        max_loan_amount=500_000.0,  # Contradiction: Scholarship should not have max loan amount!
        source_url="https://scholarships.gov.in",
        evidence_excerpts=["Educational grant covering full college tuition and living stipend."],
    )

    report = validator.validate_scheme(scheme)
    assert report.validation_status == ValidationStatusEnum.INVALID
    assert report.contradictions_found is True
    assert any(i.rule == "type_loan_contradiction" for i in report.issues)


def test_validator_rejects_missing_required_fields():
    """Verify missing title or description produces CRITICAL issues and INVALID status."""
    validator = DeterministicSchemeValidator()
    scheme = CandidateScheme(
        title="P",  # Too short (< 5 chars)
        description="Short",  # Too short (< 20 chars)
        source_url="https://myscheme.gov.in",
    )

    report = validator.validate_scheme(scheme)
    assert report.validation_status == ValidationStatusEnum.INVALID
    assert any(i.field == "title" and i.severity == ValidationIssueSeverity.CRITICAL for i in report.issues)
    assert any(i.field == "description" and i.severity == ValidationIssueSeverity.CRITICAL for i in report.issues)


def test_validator_rejects_negative_loan_amount():
    """Verify negative loan amount produces CRITICAL validation issue."""
    validator = DeterministicSchemeValidator()
    scheme = CandidateScheme(
        title="Subsidized Livelihood Loan",
        description="Concessional credit program for rural artisans and small shop owners.",
        scheme_type=SchemeTypeEnum.REPAYABLE_LOAN,
        max_loan_amount=-50000.0,  # Negative value
        source_url="https://jansamarth.in",
        evidence_excerpts=["Concessional credit program for rural artisans."],
    )

    report = validator.validate_scheme(scheme)
    assert report.validation_status == ValidationStatusEnum.INVALID
    assert any(i.rule == "non_negative" for i in report.issues)


def test_validator_flags_missing_evidence():
    """Verify lack of source evidence excerpts generates WARNING."""
    validator = DeterministicSchemeValidator()
    scheme = CandidateScheme(
        title="National Apprenticeship Promotion Scheme",
        description="Stipend support for industrial on-the-job training programs.",
        scheme_type=SchemeTypeEnum.SUBSIDY,
        source_url="https://services.india.gov.in",
        evidence_excerpts=[],
        source_excerpt=None,
    )

    report = validator.validate_scheme(scheme)
    assert report.has_grounded_evidence is False
    assert any(i.rule == "missing_source_evidence" for i in report.issues)
