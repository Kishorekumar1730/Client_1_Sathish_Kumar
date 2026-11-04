"""Unit tests for Specification Appendix B Minimum Run Summary generator."""

from datetime import UTC, datetime

import pytest

from app.agent.summary import RunSummaryService
from app.schemas.agent import (
    CandidateScheme,
    DryRunCandidateResult,
    DuplicateCheckResult,
    DuplicateClassificationEnum,
    FetchResult,
    FetchStatus,
    LinkStatusEnum,
    LinkVerificationResult,
    ReviewItem,
    ReviewItemPriority,
    SchemeTypeEnum,
    SchemeValidationReport,
    ValidationStatusEnum,
)


@pytest.fixture
def summary_service():
    svc = RunSummaryService()
    svc.clear()
    return svc


def test_appendix_b_run_summary_generation(summary_service):
    start = datetime.now(UTC)
    fetch_res = FetchResult(
        status=FetchStatus.SUCCESS,
        url="https://myscheme.gov.in",
        final_url="https://www.myscheme.gov.in",
        status_code=200,
        content_bytes=15000,
    )
    scheme = CandidateScheme(
        title="Test Scheme",
        description="Scheme description for testing run summary telemetry.",
        scheme_type=SchemeTypeEnum.GRANT,
        source_url="https://myscheme.gov.in/test",
    )
    val_report = SchemeValidationReport(
        scheme_title="Test Scheme",
        validation_status=ValidationStatusEnum.VALID,
    )
    dup_res = DuplicateCheckResult(
        classification=DuplicateClassificationEnum.UNIQUE_CANDIDATE,
        reason="Unique record",
    )
    link_info = LinkVerificationResult(
        url="https://myscheme.gov.in/info",
        link_status=LinkStatusEnum.VERIFIED,
        http_status_code=200,
    )
    link_app = LinkVerificationResult(
        url="https://myscheme.gov.in/app",
        link_status=LinkStatusEnum.BROKEN,
        http_status_code=404,
    )

    candidate = DryRunCandidateResult(
        scheme=scheme,
        validation=val_report,
        duplicate_check=dup_res,
        information_link_verification=link_info,
        application_link_verification=link_app,
    )

    review_item = ReviewItem(
        item_id="rev-1",
        run_id="run-001",
        entity_type="outbound_link",
        entity_title="Test Scheme",
        source_url="https://myscheme.gov.in/app",
        reason="Application link returned HTTP 404",
        priority=ReviewItemPriority.HIGH,
    )

    end = datetime.now(UTC)
    summary = summary_service.create_run_summary(
        run_id="run-001",
        start_time=start,
        end_time=end,
        trigger="dry_run",
        fetch_result=fetch_res,
        candidate_results=[candidate],
        sources_enabled=8,
        sources_disabled=0,
        review_items=[review_item],
        errors=[],
    )

    # Verify Appendix B fields
    assert summary.run_id == "run-001"
    assert summary.pages_fetched == 1
    assert summary.pages_failed == 0
    assert summary.extraction_successes == 1
    assert summary.records_inserted == 0  # Zero-mutation
    assert summary.records_updated == 0   # Zero-mutation
    assert summary.records_verified == 1
    assert summary.links_valid == 1
    assert summary.links_broken == 1
    assert len(summary.high_priority_review_items) == 1
    assert "Application link returned HTTP 404" in summary.high_priority_review_items[0]

    # Verify retrieval
    latest = summary_service.get_latest_run()
    assert latest is not None
    assert latest.run_id == "run-001"

