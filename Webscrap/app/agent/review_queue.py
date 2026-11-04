"""Human-in-the-loop Review Queue Service for GovSchemes AI Agent.

Captures broken outbound links, uncertain lifecycle statuses, contradictory extractions,
and probable duplicate candidates for human administrative review prior to publication.
STRICT RULE: Operates under Zero-Database-Mutation Guarantee.
"""

import threading
import uuid
from datetime import UTC, datetime

from app.core.logging import get_logger
from app.schemas.agent import (
    CandidateScheme,
    DuplicateCheckResult,
    DuplicateClassificationEnum,
    LifecycleStatusEnum,
    LinkStatusEnum,
    LinkVerificationResult,
    ReviewItem,
    ReviewItemPriority,
    ReviewItemStatus,
    ReviewQueueStats,
    SchemeValidationReport,
    ValidationStatusEnum,
)

logger = get_logger(__name__)


def get_utc_now() -> datetime:
    return datetime.now(UTC)


class ReviewQueueService:
    """In-memory thread-safe review queue for staging candidate triage."""

    def __init__(self):
        self._lock = threading.Lock()
        self._items: dict[str, ReviewItem] = {}

    def add_item(
        self,
        run_id: str,
        entity_type: str,
        entity_title: str,
        source_url: str,
        reason: str,
        priority: ReviewItemPriority,
        evidence: str | None = None,
    ) -> ReviewItem:
        """Add an item to the review queue."""
        item_id = f"rev-{uuid.uuid4().hex[:10]}"
        item = ReviewItem(
            item_id=item_id,
            run_id=run_id,
            entity_type=entity_type,
            entity_title=entity_title,
            source_url=source_url,
            reason=reason,
            priority=priority,
            evidence=evidence,
            status=ReviewItemStatus.PENDING,
            created_at=get_utc_now(),
        )
        with self._lock:
            self._items[item_id] = item
        logger.info(
            "Review queue item added [%s]: %s (Priority: %s)",
            item_id,
            reason,
            priority.value,
        )
        return item

    def get_items(
        self,
        status: ReviewItemStatus | None = None,
        priority: ReviewItemPriority | None = None,
        limit: int = 50,
    ) -> list[ReviewItem]:
        """Retrieve items filtered by status and priority."""
        with self._lock:
            items = list(self._items.values())

        if status:
            items = [i for i in items if i.status == status]
        if priority:
            items = [i for i in items if i.priority == priority]

        items.sort(key=lambda x: x.created_at, reverse=True)
        return items[:limit]

    def get_item_by_id(self, item_id: str) -> ReviewItem | None:
        """Fetch a single review item."""
        with self._lock:
            return self._items.get(item_id)

    def resolve_item(
        self,
        item_id: str,
        resolved_by: str = "admin",
        notes: str | None = None,
        status: ReviewItemStatus = ReviewItemStatus.RESOLVED,
    ) -> ReviewItem | None:
        """Mark an item as resolved or dismissed."""
        with self._lock:
            item = self._items.get(item_id)
            if not item:
                return None
            item.status = status
            item.resolved_at = get_utc_now()
            item.resolved_by = resolved_by
            item.resolution_notes = notes
            logger.info("Review queue item [%s] marked as %s by %s", item_id, status.value, resolved_by)
            return item

    def get_stats(self) -> ReviewQueueStats:
        """Calculate summary statistics for review queue."""
        with self._lock:
            items = list(self._items.values())

        total = len(items)
        pending = sum(1 for i in items if i.status == ReviewItemStatus.PENDING)
        resolved = sum(1 for i in items if i.status == ReviewItemStatus.RESOLVED)
        critical = sum(
            1 for i in items if i.status == ReviewItemStatus.PENDING and i.priority == ReviewItemPriority.CRITICAL
        )
        high = sum(
            1 for i in items if i.status == ReviewItemStatus.PENDING and i.priority == ReviewItemPriority.HIGH
        )

        return ReviewQueueStats(
            total_items=total,
            pending_items=pending,
            resolved_items=resolved,
            critical_items=critical,
            high_items=high,
        )

    def evaluate_and_route(
        self,
        run_id: str,
        scheme: CandidateScheme,
        validation: SchemeValidationReport,
        dup_check: DuplicateCheckResult,
        info_link_res: LinkVerificationResult | None = None,
        app_link_res: LinkVerificationResult | None = None,
    ) -> list[ReviewItem]:
        """Evaluate candidate pipeline artifacts and automatically enqueue review items for anomalies."""
        enqueued: list[ReviewItem] = []

        # 1. Validation Contradictions & Failures
        if validation.validation_status in (ValidationStatusEnum.INVALID, ValidationStatusEnum.REQUIRES_REVIEW):
            prio = ReviewItemPriority.CRITICAL if validation.contradictions_found else ReviewItemPriority.HIGH
            issues_summary = "; ".join([i.message for i in validation.issues[:3]])
            enqueued.append(
                self.add_item(
                    run_id=run_id,
                    entity_type="scheme_validation",
                    entity_title=scheme.title,
                    source_url=scheme.source_url,
                    reason=f"Validation {validation.validation_status.value}: {issues_summary}",
                    priority=prio,
                    evidence=scheme.source_excerpt or (scheme.evidence_excerpts[0] if scheme.evidence_excerpts else None),
                )
            )

        # 2. Lifecycle Status Ambiguity
        if scheme.lifecycle_status in (LifecycleStatusEnum.STATUS_UNKNOWN, LifecycleStatusEnum.PROPOSED):
            enqueued.append(
                self.add_item(
                    run_id=run_id,
                    entity_type="lifecycle_status",
                    entity_title=scheme.title,
                    source_url=scheme.source_url,
                    reason=f"Uncertain or proposed lifecycle state: {scheme.lifecycle_status.value}. Publication withheld.",
                    priority=ReviewItemPriority.MEDIUM,
                    evidence=scheme.source_excerpt,
                )
            )

        # 3. Probable Duplicate Detection
        if dup_check.classification == DuplicateClassificationEnum.PROBABLE_DUPLICATE:
            enqueued.append(
                self.add_item(
                    run_id=run_id,
                    entity_type="duplicate_candidate",
                    entity_title=scheme.title,
                    source_url=scheme.source_url,
                    reason=f"Probable duplicate of '{dup_check.matched_title}' (Jaccard similarity: {dup_check.similarity_score:.2f})",
                    priority=ReviewItemPriority.HIGH,
                    evidence=f"Candidate: {scheme.title} | Matched: {dup_check.matched_title}",
                )
            )

        # 4. Outbound Link Failures
        for link_res, link_label in [(info_link_res, "Information URL"), (app_link_res, "Application URL")]:
            if link_res and link_res.link_status in (LinkStatusEnum.BROKEN, LinkStatusEnum.ACCESS_DENIED):
                enqueued.append(
                    self.add_item(
                        run_id=run_id,
                        entity_type="outbound_link",
                        entity_title=scheme.title,
                        source_url=link_res.url,
                        reason=f"{link_label} probe returned {link_res.link_status.value} ({link_res.notes or link_res.http_status_code})",
                        priority=ReviewItemPriority.HIGH if "Application" in link_label else ReviewItemPriority.MEDIUM,
                        evidence=f"Probed URL: {link_res.url}",
                    )
                )

        return enqueued

    def clear(self):
        """Reset queue for test isolation."""
        with self._lock:
            self._items.clear()


# Global singleton instance
default_review_queue = ReviewQueueService()

