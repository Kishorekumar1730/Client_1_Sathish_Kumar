"""Unit tests for Human-in-the-Loop Review Queue Service."""

import pytest

from app.agent.review_queue import ReviewQueueService
from app.schemas.agent import (
    CandidateScheme,
    DuplicateCheckResult,
    DuplicateClassificationEnum,
    LifecycleStatusEnum,
    LinkStatusEnum,
    LinkVerificationResult,
    ReviewItemPriority,
    ReviewItemStatus,
    SchemeTypeEnum,
    SchemeValidationReport,
    ValidationIssue,
    ValidationIssueSeverity,
    ValidationStatusEnum,
)


@pytest.fixture
def queue():
    q = ReviewQueueService()
    q.clear()
    return q


def test_add_and_get_review_item(queue):
    item = queue.add_item(
        run_id="run-test001",
        entity_type="scheme_validation",
        entity_title="Test Scheme",
        source_url="https://myscheme.gov.in/test",
        reason="Validation failed",
        priority=ReviewItemPriority.CRITICAL,
    )
    assert item.item_id.startswith("rev-")
    assert item.status == ReviewItemStatus.PENDING

    items = queue.get_items()
    assert len(items) == 1
    assert items[0].item_id == item.item_id


def test_filter_by_status_and_priority(queue):
    queue.add_item("run-1", "scheme", "Scheme 1", "https://myscheme.gov.in/1", "Issue 1", ReviewItemPriority.LOW)
    item_crit = queue.add_item("run-1", "scheme", "Scheme 2", "https://myscheme.gov.in/2", "Issue 2", ReviewItemPriority.CRITICAL)

    crit_items = queue.get_items(priority=ReviewItemPriority.CRITICAL)
    assert len(crit_items) == 1
    assert crit_items[0].item_id == item_crit.item_id

    queue.resolve_item(item_crit.item_id, notes="Approved by reviewer")
    pending = queue.get_items(status=ReviewItemStatus.PENDING)
    assert len(pending) == 1
    resolved = queue.get_items(status=ReviewItemStatus.RESOLVED)
    assert len(resolved) == 1


def test_evaluate_and_route_contradiction_and_links(queue):
    scheme = CandidateScheme(
        title="Contradictory Scheme",
        description="A scheme description for testing review queue routing.",
        scheme_type=SchemeTypeEnum.SCHOLARSHIP,
        source_url="https://scholarships.gov.in/test",
        lifecycle_status=LifecycleStatusEnum.PROPOSED,
    )
    val_report = SchemeValidationReport(
        scheme_title="Contradictory Scheme",
        validation_status=ValidationStatusEnum.INVALID,
        contradictions_found=True,
        issues=[
            ValidationIssue(
                field="max_loan_amount",
                rule="type_loan_contradiction",
                severity=ValidationIssueSeverity.CRITICAL,
                message="Contradiction detected",
            )
        ],
    )
    dup_result = DuplicateCheckResult(
        classification=DuplicateClassificationEnum.PROBABLE_DUPLICATE,
        matched_title="Matched Existing Scheme",
        similarity_score=0.75,
        reason="High token overlap",
    )
    link_broken = LinkVerificationResult(
        url="https://broken-portal.gov.in",
        link_status=LinkStatusEnum.BROKEN,
        http_status_code=404,
    )

    enqueued = queue.evaluate_and_route(
        run_id="run-test",
        scheme=scheme,
        validation=val_report,
        dup_check=dup_result,
        app_link_res=link_broken,
    )

    # Should have enqueued: validation contradiction, proposed lifecycle, probable duplicate, broken link
    assert len(enqueued) >= 3
    stats = queue.get_stats()
    assert stats.total_items >= 3
    assert stats.pending_items >= 3

