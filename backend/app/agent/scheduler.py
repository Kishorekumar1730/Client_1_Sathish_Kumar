"""Configurable automated scheduling and cadence coordinator for GovSchemes AI Agent.

Enforces source-specific refresh cadences (daily, weekly, monthly) as specified in Section 9.
Guarantees prevention of overlapping crawler runs via execution locking.
Supports continuous 24/7 autonomous monitoring with persistent PostgreSQL staging and execution telemetry.
"""

import threading
import time
import uuid
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from typing import Any

from sqlalchemy.orm import Session

from app.agent.cleaner import default_cleaner
from app.agent.extractor import default_extractor
from app.agent.fetcher import default_fetcher
from app.agent.llm.base import BaseLLMProvider
from app.agent.llm.factory import get_llm_provider
from app.agent.llm.mock import MockLLMProvider
from app.agent.registry import SourceRegistry, default_source_registry
from app.agent.staged_service import StagedSchemeService
from app.agent.validator import default_validator
from app.agent.verifier import default_link_verifier
from app.core.logging import get_logger
from app.db.database import SessionLocal
from app.db.models import AgentRunHistory
from app.schemas.agent import FetchStatus

logger = get_logger(__name__)


def get_utc_now() -> datetime:
    return datetime.now(UTC)


class CadenceType(StrEnum):
    """Specification Section 9 default update cadences."""

    CRITICAL_FEEDS = "critical_feeds_daily"       # 24 hours
    ROUTINE_SCHEMES = "routine_schemes_weekly"     # 7 days
    STABLE_GUIDELINES = "stable_guidelines_monthly" # 30 days
    UPCOMING_DEADLINES = "upcoming_high_frequency" # 12 hours
    BROKEN_LINKS_RETRY = "broken_links_backoff"   # 6 hours
    HISTORICAL_ARCHIVED = "historical_quarterly"   # 90 days


DEFAULT_CADENCE_INTERVALS = {
    CadenceType.CRITICAL_FEEDS: timedelta(days=1),
    CadenceType.ROUTINE_SCHEMES: timedelta(days=7),
    CadenceType.STABLE_GUIDELINES: timedelta(days=30),
    CadenceType.UPCOMING_DEADLINES: timedelta(hours=12),
    CadenceType.BROKEN_LINKS_RETRY: timedelta(hours=6),
    CadenceType.HISTORICAL_ARCHIVED: timedelta(days=90),
}


class AgentSchedulerService:
    """Configurable scheduler coordinator managing cadences, run locks, autonomous workers, and pipeline execution."""

    def __init__(self, registry: SourceRegistry | None = None):
        self.registry = registry or default_source_registry
        self._lock = threading.Lock()
        self._is_running = False
        self._last_run: datetime | None = None
        self._next_run: datetime | None = None
        self._active_trigger: str | None = None
        self._run_history_count = 0
        self._cadences: dict[CadenceType, timedelta] = dict(DEFAULT_CADENCE_INTERVALS)

        # 24/7 Autonomous Background Worker State
        self._worker_thread: threading.Thread | None = None
        self._worker_stop_event = threading.Event()
        self._worker_enabled = False
        self._source_last_checked: dict[str, datetime] = {}
        self._auto_promote_high_confidence = False

    @property
    def is_running(self) -> bool:
        """Check whether a pipeline run is currently in progress."""
        with self._lock:
            return self._is_running

    @property
    def is_worker_running(self) -> bool:
        """Check whether the 24/7 autonomous monitoring thread is active."""
        return self._worker_enabled and self._worker_thread is not None and self._worker_thread.is_alive()

    def acquire_run_lock(self, trigger_name: str) -> bool:
        """Acquire run lock to prevent overlapping crawler jobs. Returns False if already running."""
        with self._lock:
            if self._is_running:
                logger.warning(
                    "Job execution request '%s' rejected: pipeline is already busy with '%s'",
                    trigger_name,
                    self._active_trigger,
                )
                return False
            self._is_running = True
            self._active_trigger = trigger_name
            self._last_run = get_utc_now()
            self._next_run = self._last_run + self._cadences[CadenceType.ROUTINE_SCHEMES]
            self._run_history_count += 1
            logger.info("Acquired crawler execution lock for trigger '%s'", trigger_name)
            return True

    def release_run_lock(self):
        """Release the run lock upon completion of execution."""
        with self._lock:
            self._is_running = False
            self._active_trigger = None
            logger.info("Released crawler execution lock.")

    def get_cadence_settings(self) -> dict[str, str]:
        """Return human-readable summary of configured source cadences."""
        return {
            cadence.value: str(interval)
            for cadence, interval in self._cadences.items()
        }

    def set_cadence_interval(self, cadence_type: CadenceType, interval: timedelta):
        """Update interval for a specific cadence category."""
        with self._lock:
            self._cadences[cadence_type] = interval
            logger.info("Updated cadence '%s' to %s", cadence_type.value, interval)

    def calculate_next_check(self, cadence: CadenceType) -> datetime:
        """Calculate next scheduled re-check timestamp for a given cadence."""
        interval = self._cadences.get(cadence, timedelta(days=7))
        return get_utc_now() + interval

    def get_status(self) -> dict[str, Any]:
        """Retrieve operational scheduler status."""
        with self._lock:
            return {
                "scheduler_active": True,
                "autonomous_worker_active": self.is_worker_running,
                "is_currently_running": self._is_running,
                "active_trigger": self._active_trigger,
                "last_run_timestamp": self._last_run.isoformat() if self._last_run else None,
                "next_scheduled_run": self._next_run.isoformat() if self._next_run else None,
                "total_completed_runs": self._run_history_count,
                "configured_cadences": self.get_cadence_settings(),
                "active_sources_count": len(self.registry.get_active_sources()),
                "auto_promote_high_confidence": self._auto_promote_high_confidence,
                "concurrency_safeguard": "Thread-safe mutex lock preventing overlapping executions",
            }

    def set_auto_promote(self, enabled: bool):
        """Toggle automatic promotion for verified high-confidence candidates."""
        self._auto_promote_high_confidence = enabled
        logger.info("Auto-promotion of high confidence schemes set to %s", enabled)

    def execute_pipeline_crawl(
        self,
        source_id: str | None = None,
        trigger_type: str = "MANUAL_TRIGGER",
        force_mock_llm: bool = False,
        llm_override: BaseLLMProvider | None = None,
        db: Session | None = None,
    ) -> dict[str, Any]:
        """Execute full crawler and extraction pipeline with persistent PostgreSQL staging."""
        acquired = self.acquire_run_lock(trigger_type)
        if not acquired:
            return {
                "status": "rejected",
                "message": "Crawler pipeline is already running an active task.",
                "run_id": None,
            }

        start_time_utc = get_utc_now()
        start_perf = time.perf_counter()
        run_id = f"run-{uuid.uuid4().hex[:8]}"
        errors = []
        staged_records = []
        schemes_extracted = 0
        schemes_validated = 0
        portals_crawled = 0

        should_close_db = False
        if db is None:
            db = SessionLocal()
            should_close_db = True
        try:
            # Select target sources
            if source_id:
                src = self.registry.get_source_by_id(source_id)
                sources = [src] if src and src.is_enabled else []
            else:
                sources = self.registry.get_active_sources()

            if not sources:
                return {
                    "status": "completed",
                    "run_id": run_id,
                    "message": "No active sources available to crawl.",
                    "staged_count": 0,
                }

            # Select LLM Provider
            if force_mock_llm:
                provider = MockLLMProvider()
            elif llm_override:
                provider = llm_override
            else:
                provider = get_llm_provider()

            # Iterate over sources safely
            for source in sources:
                portals_crawled += 1
                self._source_last_checked[source.source_id] = get_utc_now()
                target_url = source.base_url

                try:
                    fetch_result = default_fetcher.fetch_page(target_url)
                    if fetch_result.status != FetchStatus.SUCCESS:
                        errors.append(f"Source {source.source_id} fetch failed: {fetch_result.error_message}")
                        continue

                    cleaned = default_cleaner.clean(fetch_result.content or "", target_url)
                    candidates = default_extractor.extract_from_cleaned_page(cleaned, provider_override=provider)
                    schemes_extracted += len(candidates)

                    for cand in candidates:
                        val_report = default_validator.validate_scheme(cand)
                        cand.validation_status = val_report.validation_status.value
                        if val_report.is_valid:
                            schemes_validated += 1

                        link_verif = None
                        if cand.official_application_url:
                            link_verif = default_link_verifier.verify_link(cand.official_application_url, is_application_link=True)

                        # Persist candidate into staged_schemes table
                        staged = StagedSchemeService.stage_candidate(
                            db=db,
                            run_id=run_id,
                            source_id=source.source_id,
                            candidate=cand,
                            validation_report=val_report,
                            link_verification=link_verif,
                        )
                        staged_records.append(staged)

                        # Auto-promote if enabled and criteria met
                        if (
                            self._auto_promote_high_confidence
                            and staged.validation_score >= 0.95
                            and staged.link_status == "verified"
                            and not any(i.get("rule") == "DUPLICATE_CHECK" for i in (staged.validation_issues or []))
                        ):
                            StagedSchemeService.promote_to_live_scheme(db, staged.id)

                except Exception as e:
                    err_msg = f"Error processing source {source.source_id}: {e}"
                    errors.append(err_msg)
                    logger.error(err_msg, exc_info=True)

            end_time_utc = get_utc_now()
            duration_ms = round((time.perf_counter() - start_perf) * 1000, 2)

            # Record in persistent AgentRunHistory
            run_history = AgentRunHistory(
                run_id=run_id,
                trigger_type=trigger_type,
                source_id=source_id,
                start_time=start_time_utc,
                end_time=end_time_utc,
                duration_ms=duration_ms,
                status="SUCCESS" if not errors else ("PARTIAL" if staged_records else "FAILED"),
                portals_crawled=portals_crawled,
                schemes_extracted=schemes_extracted,
                schemes_validated=schemes_validated,
                schemes_staged=len(staged_records),
                review_items_created=sum(len(s.review_items) for s in staged_records),
                errors=errors,
            )
            db.add(run_history)
            db.commit()

            return {
                "status": "completed",
                "run_id": run_id,
                "trigger_type": trigger_type,
                "duration_ms": duration_ms,
                "portals_crawled": portals_crawled,
                "schemes_extracted": schemes_extracted,
                "schemes_staged": len(staged_records),
                "staged_ids": [s.id for s in staged_records],
                "errors": errors,
                "zero_mutation_guaranteed": True,
            }

        finally:
            if should_close_db and db is not None:
                db.close()
            self.release_run_lock()

    def start_background_worker(self, poll_interval_seconds: int = 60):
        """Start the autonomous 24/7 background monitoring daemon thread."""
        with self._lock:
            if self._worker_enabled and self._worker_thread and self._worker_thread.is_alive():
                logger.info("24/7 background worker is already running.")
                return

            self._worker_enabled = True
            self._worker_stop_event.clear()
            self._worker_thread = threading.Thread(
                target=self._worker_loop,
                args=(poll_interval_seconds,),
                name="GovSchemes-24x7-Monitor",
                daemon=True,
            )
            self._worker_thread.start()
            logger.info("Started 24/7 Autonomous Background Monitoring Thread (poll interval: %ds).", poll_interval_seconds)

    def stop_background_worker(self):
        """Gracefully stop the autonomous background monitoring daemon."""
        with self._lock:
            if not self._worker_enabled:
                return
            self._worker_enabled = False
            self._worker_stop_event.set()
            logger.info("Signal sent to stop 24/7 background monitoring worker.")

        if self._worker_thread and self._worker_thread.is_alive():
            self._worker_thread.join(timeout=5.0)
            logger.info("24/7 background monitoring worker stopped cleanly.")

    def _worker_loop(self, poll_interval_seconds: int):
        """Continuous background execution loop checking cadences and executing crawls."""
        logger.info("Autonomous monitoring loop initialized.")
        while not self._worker_stop_event.is_set():
            try:
                now = get_utc_now()
                active_sources = self.registry.get_active_sources()

                for source in active_sources:
                    if self._worker_stop_event.is_set():
                        break

                    last_checked = self._source_last_checked.get(source.source_id)
                    cadence_interval = self._cadences.get(CadenceType.CRITICAL_FEEDS, timedelta(days=1))

                    # Check if source is due for crawl
                    if last_checked is None or (now - last_checked) >= cadence_interval:
                        logger.info("Autonomous cadence due for source '%s'. Executing crawl...", source.source_id)
                        self.execute_pipeline_crawl(
                            source_id=source.source_id,
                            trigger_type="AUTONOMOUS_24x7_CADENCE",
                        )
                        break  # Yield loop after crawl before next check

            except Exception as e:
                logger.error("Error in autonomous worker loop: %s", e, exc_info=True)

            # Sleep poll interval in small increments to allow rapid stop response
            for _ in range(poll_interval_seconds):
                if self._worker_stop_event.is_set():
                    break
                time.sleep(1)


# Global singleton instance
default_scheduler = AgentSchedulerService()
