"""Operations Run Summary telemetry generator and tracker for GovSchemes AI Agent.

Implements the complete, 30-metric Specification Appendix B Minimum Run Summary schema.
Maintains execution run history in memory for administrative audit.
"""

import threading
from datetime import UTC, datetime

from app.core.logging import get_logger
from app.schemas.agent import (
    DryRunCandidateResult,
    FetchResult,
    FetchStatus,
    LinkStatusEnum,
    ReviewItem,
    ReviewItemPriority,
    RunSummary,
    ValidationStatusEnum,
)

logger = get_logger(__name__)


def get_utc_now() -> datetime:
    return datetime.now(UTC)


class RunSummaryService:
    """Collects and aggregates run execution telemetry adhering to Appendix B."""

    def __init__(self):
        self._lock = threading.Lock()
        self._runs: list[RunSummary] = []

    def create_run_summary(
        self,
        run_id: str,
        start_time: datetime,
        end_time: datetime,
        trigger: str,
        fetch_result: FetchResult,
        candidate_results: list[DryRunCandidateResult],
        sources_enabled: int,
        sources_disabled: int,
        review_items: list[ReviewItem],
        errors: list[str],
        next_scheduled_run: datetime | None = None,
    ) -> RunSummary:
        """Build and record an Appendix B compliant RunSummary."""
        pages_fetched = 1 if fetch_result.status == FetchStatus.SUCCESS else 0
        pages_failed = 1 if fetch_result.status != FetchStatus.SUCCESS else 0

        extraction_attempts = 1
        extraction_successes = 1 if candidate_results else 0

        # Tally candidate verification states
        records_verified = 0
        records_pending = 0
        records_rejected = 0

        for cr in candidate_results:
            if cr.validation.validation_status == ValidationStatusEnum.VALID:
                records_verified += 1
            elif cr.validation.validation_status in (ValidationStatusEnum.WARNING, ValidationStatusEnum.REQUIRES_REVIEW):
                records_pending += 1
            else:
                records_rejected += 1

        # Tally duplicates
        duplicates_queued = sum(
            1 for cr in candidate_results if cr.duplicate_check.classification.value == "probable_duplicate"
        )
        duplicates_merged = sum(
            1 for cr in candidate_results if cr.duplicate_check.classification.value == "exact_duplicate"
        )

        # Tally link statuses
        links_valid = 0
        links_redirected = 0
        links_broken = 0
        links_blocked = 0

        for cr in candidate_results:
            for lk in [cr.information_link_verification, cr.application_link_verification]:
                if not lk:
                    continue
                if lk.link_status in (LinkStatusEnum.VERIFIED, LinkStatusEnum.INFORMATION_ONLY):
                    links_valid += 1
                elif lk.link_status == LinkStatusEnum.REDIRECTED:
                    links_redirected += 1
                elif lk.link_status == LinkStatusEnum.BROKEN:
                    links_broken += 1
                elif lk.link_status in (LinkStatusEnum.ACCESS_DENIED, LinkStatusEnum.RATE_LIMITED):
                    links_blocked += 1

        # Classify top errors
        top_errors: dict[str, int] = {}
        if fetch_result.status != FetchStatus.SUCCESS:
            cat = fetch_result.status.value
            top_errors[cat] = top_errors.get(cat, 0) + 1

        for err in errors:
            key = err.split(":")[0] if ":" in err else err[:30]
            top_errors[key] = top_errors.get(key, 0) + 1

        high_priority_items = [
            f"[{item.priority.value}] {item.entity_title}: {item.reason}"
            for item in review_items
            if item.priority in (ReviewItemPriority.CRITICAL, ReviewItemPriority.HIGH)
        ]

        summary = RunSummary(
            run_id=run_id,
            start_time=start_time,
            end_time=end_time,
            trigger=trigger,
            policy_version="1.0.0-phase2b",
            config_version="2026.10.28-v1",
            sources_enabled=sources_enabled,
            sources_disabled=sources_disabled,
            urls_discovered=len(candidate_results),
            pages_fetched=pages_fetched,
            pages_unchanged=0,
            pages_failed=pages_failed,
            extraction_attempts=extraction_attempts,
            extraction_successes=extraction_successes,
            records_inserted=0,  # Strict Zero-DB-Mutation policy
            records_updated=0,   # Strict Zero-DB-Mutation policy
            records_unchanged=len(candidate_results),
            duplicates_merged=duplicates_merged,
            duplicates_queued=duplicates_queued,
            records_verified=records_verified,
            records_pending=records_pending,
            records_rejected=records_rejected,
            links_valid=links_valid,
            links_redirected=links_redirected,
            links_broken=links_broken,
            links_blocked=links_blocked,
            status_changes=0,
            retries=0,
            database_failures=0,
            top_error_categories=top_errors,
            next_scheduled_run=next_scheduled_run,
            high_priority_review_items=high_priority_items,
        )

        with self._lock:
            self._runs.append(summary)
            if len(self._runs) > 20:
                self._runs.pop(0)

        logger.info(
            "Recorded RunSummary [%s]: fetched=%d, candidates=%d, verified=%d, pending=%d, broken_links=%d",
            run_id,
            summary.pages_fetched,
            len(candidate_results),
            records_verified,
            records_pending,
            links_broken,
        )
        return summary

    def get_latest_run(self) -> RunSummary | None:
        """Fetch the most recent run summary."""
        with self._lock:
            return self._runs[-1] if self._runs else None

    def get_all_runs(self, limit: int = 10) -> list[RunSummary]:
        """Retrieve historical run summaries."""
        with self._lock:
            return list(reversed(self._runs))[:limit]

    def clear(self):
        """Reset history for tests."""
        with self._lock:
            self._runs.clear()


# Global singleton instance
default_run_summary_service = RunSummaryService()

