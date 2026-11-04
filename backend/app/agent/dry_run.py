"""Dry-run pipeline orchestrator for GovSchemes AI Agent.

Executes the complete processing flow from fetch, clean, LLM extraction, deterministic validation,
in-memory duplicate detection, and outbound link verification without persisting any data.
STRICT RULE: All database INSERT, UPDATE, and DELETE operations are prohibited.
"""

import time
import uuid
from datetime import UTC, datetime

from app.agent.cleaner import HTMLContentCleaner, default_cleaner
from app.agent.duplicates import InMemoryDuplicateDetector, default_duplicate_detector
from app.agent.extractor import SchemeExtractorService, default_extractor
from app.agent.fetcher import SafeWebpageFetcher, default_fetcher
from app.agent.llm.base import BaseLLMProvider
from app.agent.llm.factory import get_llm_provider
from app.agent.llm.mock import MockLLMProvider
from app.agent.registry import SourceRegistry, default_source_registry
from app.agent.review_queue import ReviewQueueService, default_review_queue
from app.agent.summary import RunSummaryService, default_run_summary_service
from app.agent.validator import DeterministicSchemeValidator, default_validator
from app.agent.verifier import SafeLinkVerifier, default_link_verifier
from app.core.logging import get_logger
from app.schemas.agent import (
    DryRunCandidateResult,
    DryRunReport,
    DryRunRequest,
    FetchResult,
    FetchStatus,
    ReviewItem,
)

logger = get_logger(__name__)


class DryRunPipelineService:
    """End-to-end dry-run extraction coordinator.

    Zero database operations are performed.
    """

    def __init__(
        self,
        fetcher: SafeWebpageFetcher | None = None,
        cleaner: HTMLContentCleaner | None = None,
        extractor: SchemeExtractorService | None = None,
        validator: DeterministicSchemeValidator | None = None,
        duplicate_detector: InMemoryDuplicateDetector | None = None,
        link_verifier: SafeLinkVerifier | None = None,
        review_queue: ReviewQueueService | None = None,
        run_summary_service: RunSummaryService | None = None,
        registry: SourceRegistry | None = None,
    ):
        self.fetcher = fetcher or default_fetcher
        self.cleaner = cleaner or default_cleaner
        self.extractor = extractor or default_extractor
        self.validator = validator or default_validator
        self.duplicate_detector = duplicate_detector or default_duplicate_detector
        self.link_verifier = link_verifier or default_link_verifier
        self.review_queue = review_queue or default_review_queue
        self.run_summary_service = run_summary_service or default_run_summary_service
        self.registry = registry or default_source_registry

    def run_dry_run(
        self,
        request: DryRunRequest,
        llm_provider_override: BaseLLMProvider | None = None,
        verify_outbound_links: bool = True,
    ) -> DryRunReport:
        """Execute full dry run on target URL and return comprehensive analytical report."""
        pipeline_start = time.perf_counter()
        start_time_utc = datetime.now(UTC)
        run_id = f"run-{uuid.uuid4().hex[:8]}"
        target_url = request.url.strip()
        warnings: list[str] = []
        errors: list[str] = []
        all_review_items: list[ReviewItem] = []

        logger.info("Initiating dry-run pipeline [%s] for URL: '%s'", run_id, target_url)

        # 1. Fetching (or use synthetic override)
        if request.html_content_override:
            logger.info("Using synthetic HTML content override for dry run testing")
            fetch_outcome = FetchResult(
                status=FetchStatus.SUCCESS,
                url=target_url,
                final_url=target_url,
                status_code=200,
                content=request.html_content_override,
                content_bytes=len(request.html_content_override.encode("utf-8")),
                elapsed_ms=0.5,
            )
        else:
            fetch_outcome = self.fetcher.fetch_page(target_url)

        if fetch_outcome.status != FetchStatus.SUCCESS:
            err_msg = f"Webpage retrieval failed with status '{fetch_outcome.status.value}': {fetch_outcome.error_message}"
            errors.append(err_msg)
            end_time_utc = datetime.now(UTC)
            failed_summary = self.run_summary_service.create_run_summary(
                run_id=run_id,
                start_time=start_time_utc,
                end_time=end_time_utc,
                trigger="dry_run",
                fetch_result=fetch_outcome,
                candidate_results=[],
                sources_enabled=len(self.registry.get_active_sources()),
                sources_disabled=len(self.registry.get_all_sources()) - len(self.registry.get_active_sources()),
                review_items=[],
                errors=errors,
            )
            return DryRunReport(
                run_id=run_id,
                source_url=target_url,
                fetch_outcome=fetch_outcome,
                page_title=None,
                extracted_candidates_count=0,
                candidate_schemes=[],
                llm_provider_used="none",
                llm_model_used="none",
                warnings=warnings,
                errors=errors,
                pipeline_duration_ms=round((time.perf_counter() - pipeline_start) * 1000, 2),
                run_summary=failed_summary,
            )

        # 2. HTML Cleaning & Structured Parsing
        cleaned_page = self.cleaner.clean(fetch_outcome.content or "", target_url)
        page_title = cleaned_page.page_title

        if cleaned_page.is_truncated:
            warnings.append("Webpage content exceeded length limit and was cleanly truncated for LLM context.")

        # 3. LLM Provider Selection
        if request.force_mock_llm:
            provider = MockLLMProvider()
        elif llm_provider_override:
            provider = llm_provider_override
        else:
            provider = get_llm_provider()

        # 4. AI-Based Scheme Extraction
        try:
            candidates = self.extractor.extract_from_cleaned_page(
                cleaned_page=cleaned_page,
                provider_override=provider,
            )
        except Exception as e:
            err_msg = f"AI extraction stage failed: {e}"
            errors.append(err_msg)
            logger.error(err_msg)
            end_time_utc = datetime.now(UTC)
            failed_summary = self.run_summary_service.create_run_summary(
                run_id=run_id,
                start_time=start_time_utc,
                end_time=end_time_utc,
                trigger="dry_run",
                fetch_result=fetch_outcome,
                candidate_results=[],
                sources_enabled=len(self.registry.get_active_sources()),
                sources_disabled=len(self.registry.get_all_sources()) - len(self.registry.get_active_sources()),
                review_items=[],
                errors=errors,
            )
            return DryRunReport(
                run_id=run_id,
                source_url=target_url,
                fetch_outcome=fetch_outcome,
                page_title=page_title,
                extracted_candidates_count=0,
                candidate_schemes=[],
                llm_provider_used=provider.provider_name,
                llm_model_used=provider.model_name,
                warnings=warnings,
                errors=errors,
                pipeline_duration_ms=round((time.perf_counter() - pipeline_start) * 1000, 2),
                run_summary=failed_summary,
            )

        # 5. Process each candidate: Validation, Duplicate Check, Link Verification
        results: list[DryRunCandidateResult] = []
        for candidate in candidates:
            # Deterministic Validation
            val_report = self.validator.validate_scheme(candidate)
            candidate.validation_status = val_report.validation_status.value

            # In-Memory Duplicate Detection
            dup_result = self.duplicate_detector.check_duplicate(candidate)
            # Register in current run session
            self.duplicate_detector.add_candidate(candidate)

            # Link Verification
            info_link_res = None
            app_link_res = None
            if verify_outbound_links:
                if candidate.official_information_url and candidate.official_information_url != target_url:
                    info_link_res = self.link_verifier.verify_link(
                        candidate.official_information_url, is_application_link=False
                    )
                if candidate.official_application_url:
                    app_link_res = self.link_verifier.verify_link(
                        candidate.official_application_url, is_application_link=True
                    )

            # Route uncertain or flagged candidates to human review queue
            enqueued_items = self.review_queue.evaluate_and_route(
                run_id=run_id,
                scheme=candidate,
                validation=val_report,
                dup_check=dup_result,
                info_link_res=info_link_res,
                app_link_res=app_link_res,
            )
            all_review_items.extend(enqueued_items)

            results.append(
                DryRunCandidateResult(
                    scheme=candidate,
                    validation=val_report,
                    duplicate_check=dup_result,
                    information_link_verification=info_link_res,
                    application_link_verification=app_link_res,
                )
            )

        end_time_utc = datetime.now(UTC)
        duration = round((time.perf_counter() - pipeline_start) * 1000, 2)

        # Build Appendix B standardized RunSummary
        run_summary = self.run_summary_service.create_run_summary(
            run_id=run_id,
            start_time=start_time_utc,
            end_time=end_time_utc,
            trigger="dry_run",
            fetch_result=fetch_outcome,
            candidate_results=results,
            sources_enabled=len(self.registry.get_active_sources()),
            sources_disabled=len(self.registry.get_all_sources()) - len(self.registry.get_active_sources()),
            review_items=all_review_items,
            errors=errors,
        )

        logger.info(
            "Dry-run pipeline complete for '%s' in %.2f ms. Extracted %d scheme(s). RunSummary: %s",
            target_url,
            duration,
            len(results),
            run_summary.run_id,
        )

        return DryRunReport(
            run_id=run_id,
            source_url=target_url,
            fetch_outcome=fetch_outcome,
            page_title=page_title,
            extracted_candidates_count=len(results),
            candidate_schemes=results,
            llm_provider_used=provider.provider_name,
            llm_model_used=provider.model_name,
            warnings=warnings,
            errors=errors,
            pipeline_duration_ms=duration,
            run_summary=run_summary,
        )


# Global singleton pipeline instance
default_dry_run_service = DryRunPipelineService()
