"""Tests for DryRunPipelineService end-to-end execution and strict database zero-mutation rules."""

from app.agent.dry_run import DryRunPipelineService
from app.schemas.agent import (
    DryRunRequest,
    FetchStatus,
    ValidationStatusEnum,
)

SYNTHETIC_PM_KISAN_HTML = """
<!DOCTYPE html>
<html>
<head><title>Pradhan Mantri Kisan Samman Nidhi</title></head>
<body>
    <h1>PM Kisan Samman Nidhi Yojana</h1>
    <p>Direct income support of Rs 6,000 per annum to all landholding farmer families across India.</p>
    <p>Financial benefit is released in three equal four-monthly installments directly into bank accounts.</p>
    <h2>Eligibility and Benefits</h2>
    <ul>
        <li>Rs 6,000 annual financial support via Direct Benefit Transfer (DBT).</li>
        <li>Applicable to all landholder farmer families subject to certain exclusion criteria.</li>
        <li>Aadhaar mandatory for registration.</li>
    </ul>
    <a href="https://pmkisan.gov.in/apply">New Farmer Registration Portal</a>
</body>
</html>
"""


def test_dry_run_pipeline_end_to_end_synthetic():
    """Verify full dry run pipeline extracts, validates, and reports without database writes."""
    service = DryRunPipelineService()
    req = DryRunRequest(
        url="https://pmkisan.gov.in/portal",
        force_mock_llm=True,
        html_content_override=SYNTHETIC_PM_KISAN_HTML,
    )

    report = service.run_dry_run(req, verify_outbound_links=False)

    assert report.source_url == "https://pmkisan.gov.in/portal"
    assert report.fetch_outcome.status == FetchStatus.SUCCESS
    assert report.page_title == "Pradhan Mantri Kisan Samman Nidhi"
    assert report.extracted_candidates_count >= 1
    assert len(report.candidate_schemes) >= 1

    cand_result = report.candidate_schemes[0]
    assert cand_result.scheme.title == "Pradhan Mantri Kisan Samman Nidhi"
    assert cand_result.validation.validation_status in (ValidationStatusEnum.VALID, ValidationStatusEnum.WARNING)
    assert cand_result.duplicate_check is not None

    # Strict Database Check
    assert "NONE" in report.database_operations_performed
    assert "prohibited" in report.database_operations_performed.lower()


def test_dry_run_handles_ssrf_blocked_url():
    """Verify dry run on private IP target aborts at fetch stage without continuing."""
    service = DryRunPipelineService()
    req = DryRunRequest(
        url="http://192.168.1.1/router-login",
        force_mock_llm=True,
    )

    report = service.run_dry_run(req, verify_outbound_links=False)
    assert report.fetch_outcome.status == FetchStatus.SSRF_BLOCKED
    assert report.extracted_candidates_count == 0
    assert len(report.errors) >= 1
