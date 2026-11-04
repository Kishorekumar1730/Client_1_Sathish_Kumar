"""Pydantic schemas for GovSchemes AI Agent pipeline: candidates, fetch, validation, and dry-run."""

from datetime import UTC, datetime
from enum import StrEnum
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


def get_utc_now() -> datetime:
    """Return timezone-aware current UTC time."""
    return datetime.now(UTC)


class FetchStatus(StrEnum):
    """Classification of safe webpage fetch outcome."""

    SUCCESS = "success"
    SSRF_BLOCKED = "ssrf_blocked"
    DOMAIN_NOT_ALLOWED = "domain_not_allowed"
    ROBOTS_DISALLOWED = "robots_disallowed"
    HTTP_403_FORBIDDEN = "access_denied_403"
    HTTP_429_RATE_LIMITED = "rate_limited_429"
    HTTP_404_NOT_FOUND = "not_found_404"
    HTTP_5XX_SERVER_ERROR = "server_error_5xx"
    TIMEOUT = "timeout"
    OVERSIZED_RESPONSE = "oversized_response"
    NETWORK_ERROR = "network_error"
    INVALID_CONTENT_TYPE = "invalid_content_type"


class FetchResult(BaseModel):
    """Result of safe webpage fetching operation."""

    status: FetchStatus
    url: str
    final_url: str | None = None
    status_code: int | None = None
    content: str | None = None
    content_bytes: int = 0
    content_type: str | None = None
    elapsed_ms: float = 0.0
    error_message: str | None = None
    redirect_history: list[str] = Field(default_factory=list)
    retrieval_timestamp: datetime = Field(default_factory=get_utc_now)


class SchemeTypeEnum(StrEnum):
    """GovSchemes supported welfare program classifications."""

    GRANT = "grant"
    SUBSIDY = "subsidy"
    SCHOLARSHIP = "scholarship"
    IN_KIND_BENEFIT = "in_kind_benefit"
    CREDIT_LINKED = "credit_linked"
    REPAYABLE_LOAN = "repayable_loan"
    MIXED = "mixed"
    UNKNOWN = "unknown"


class LifecycleStatusEnum(StrEnum):
    """Specification Appendix A controlled program lifecycle states."""

    ACTIVE = "ACTIVE"
    UPCOMING_CONFIRMED = "UPCOMING_CONFIRMED"
    PROPOSED = "PROPOSED"
    ANNOUNCED_UNSCHEDULED = "ANNOUNCED_UNSCHEDULED"
    PAST_WINDOW_CLOSED = "PAST_WINDOW_CLOSED"
    SUSPENDED_OR_PAUSED = "SUSPENDED_OR_PAUSED"
    DISCONTINUED = "DISCONTINUED"
    HISTORICAL_ARCHIVED = "HISTORICAL_ARCHIVED"
    STATUS_UNKNOWN = "STATUS_UNKNOWN"


class VerificationStatusEnum(StrEnum):
    """Specification Appendix A controlled information verification states."""

    UNVERIFIED = "UNVERIFIED"
    NEEDS_REVIEW = "NEEDS_REVIEW"
    VERIFIED_OFFICIAL = "VERIFIED_OFFICIAL"
    LINK_BROKEN = "LINK_BROKEN"
    SUPERSEDED = "SUPERSEDED"
    REJECTED = "REJECTED"


class PublicationStatusEnum(StrEnum):
    """Specification Appendix A controlled publication lifecycle states."""

    CANDIDATE = "CANDIDATE"
    IN_REVIEW = "IN_REVIEW"
    APPROVED = "APPROVED"
    PUBLISHED = "PUBLISHED"
    ARCHIVED = "ARCHIVED"
    REJECTED = "REJECTED"


class ProgramMechanismTypeEnum(StrEnum):
    """Specification Appendix A controlled program mechanism types."""

    GRANT = "GRANT"
    CASH_BENEFIT = "CASH_BENEFIT"
    SUBSIDY = "SUBSIDY"
    SCHOLARSHIP = "SCHOLARSHIP"
    IN_KIND_BENEFIT = "IN_KIND_BENEFIT"
    CREDIT_LINKED_SCHEME = "CREDIT_LINKED_SCHEME"
    LOAN_PRODUCT = "LOAN_PRODUCT"
    MIXED = "MIXED"
    UNKNOWN = "UNKNOWN"


class JurisdictionTierEnum(StrEnum):
    """Specification Section 4.5 controlled governance jurisdictions."""

    UNION = "UNION"
    STATE = "STATE"
    UNION_TERRITORY = "UNION_TERRITORY"
    MULTI_STATE = "MULTI_STATE"
    DISTRICT_LOCAL = "DISTRICT_LOCAL"
    PUBLIC_SECTOR_INSTITUTION = "PUBLIC_SECTOR_INSTITUTION"
    OTHER_AUTHORIZED = "OTHER_AUTHORIZED"


class URLTypeEnum(StrEnum):
    """Specification Appendix A controlled URL types."""

    OFFICIAL_INFORMATION = "OFFICIAL_INFORMATION"
    OFFICIAL_APPLICATION = "OFFICIAL_APPLICATION"
    GUIDELINE = "GUIDELINE"
    NOTIFICATION = "NOTIFICATION"
    FAQ = "FAQ"
    PDF_DOCUMENT = "PDF_DOCUMENT"
    FEED = "FEED"
    API = "API"
    ALTERNATE = "ALTERNATE"
    UNKNOWN = "UNKNOWN"


class CandidateScheme(BaseModel):
    """Structured candidate scheme extracted by AI from untrusted webpage text."""

    title: str = Field(description="Official name of the scheme or loan program")
    description: str = Field(description="Factual description extracted verbatim or summarized from source")
    scheme_type: SchemeTypeEnum = Field(default=SchemeTypeEnum.UNKNOWN, description="Classification of the program")
    mechanism_type: ProgramMechanismTypeEnum = Field(default=ProgramMechanismTypeEnum.UNKNOWN, description="Detailed program mechanism type")
    lifecycle_status: LifecycleStatusEnum = Field(default=LifecycleStatusEnum.STATUS_UNKNOWN, description="Program operational lifecycle status")
    verification_status: VerificationStatusEnum = Field(default=VerificationStatusEnum.UNVERIFIED, description="Official verification status")
    publication_status: PublicationStatusEnum = Field(default=PublicationStatusEnum.CANDIDATE, description="Publication staging status")
    department: str | None = Field(default=None, description="Ministry or government department administering the scheme")
    state_applicability: str = Field(default="All India", description="State applicability (e.g. 'All India', 'Karnataka')")
    district_applicability: str | None = Field(default=None, description="Specific district if applicable")
    benefits: list[str] = Field(default_factory=list, description="Explicit bulleted benefits extracted from page")
    eligibility_rules: dict[str, Any] = Field(default_factory=dict, description="Structured eligibility criteria (age, income, category)")
    required_documents: list[str] = Field(default_factory=list, description="List of required application documents")
    application_type: str = Field(default="unknown", description="Application mode: online_portal, offline_office, onsite_enquiry, unknown")
    max_loan_amount: float | None = Field(default=None, description="Maximum loan limit in INR if explicitly documented")
    official_information_url: str | None = Field(default=None, description="Direct URL to official guidelines or scheme portal")
    official_application_url: str | None = Field(default=None, description="Direct URL to the application form or portal")
    source_url: str = Field(description="Webpage from which this candidate record was extracted")
    evidence_excerpts: list[str] = Field(default_factory=list, description="Verbatim textual snippets supporting the extraction")
    extraction_status: str = Field(default="extracted", description="Extraction state: extracted, partial, failed")
    validation_status: str = Field(default="unverified", description="Deterministic validation status: valid, warning, requires_review, invalid, unverified")
    extraction_notes: str | None = Field(default=None, description="Notes or limitations recorded during extraction")
    jurisdiction: str = Field(default="Central", description="Central, State, or Local")
    aliases: list[str] = Field(default_factory=list, description="Alternative names or acronyms")
    source_excerpt: str | None = Field(default=None, description="Primary supporting excerpt from source HTML")

    model_config = ConfigDict(extra="ignore")


class ValidationStatusEnum(StrEnum):
    """Outcome status for deterministic scheme data validation."""

    VALID = "valid"
    WARNING = "warning"
    REQUIRES_REVIEW = "requires_review"
    INVALID = "invalid"


class ValidationIssueSeverity(StrEnum):
    """Severity of a validation finding."""

    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"


class ValidationIssue(BaseModel):
    """Individual rule violation or finding."""

    field: str
    rule: str
    severity: ValidationIssueSeverity
    message: str


class SchemeValidationReport(BaseModel):
    """Comprehensive validation report for a single candidate scheme."""

    scheme_title: str
    validation_status: ValidationStatusEnum
    issues: list[ValidationIssue] = Field(default_factory=list)
    has_grounded_evidence: bool = True
    contradictions_found: bool = False
    validation_timestamp: datetime = Field(default_factory=get_utc_now)

    @property
    def is_valid(self) -> bool:
        """Helper property indicating whether scheme passed validation without critical errors."""
        return self.validation_status in [ValidationStatusEnum.VALID, ValidationStatusEnum.WARNING]


class DuplicateClassificationEnum(StrEnum):
    """In-memory duplicate detection outcome."""

    UNIQUE_CANDIDATE = "unique_candidate"
    EXACT_DUPLICATE = "exact_duplicate"
    PROBABLE_DUPLICATE = "probable_duplicate"


class DuplicateCheckResult(BaseModel):
    """Duplicate detection result evaluated against current run in-memory records."""

    classification: DuplicateClassificationEnum
    matched_title: str | None = None
    similarity_score: float = 0.0
    reason: str
    disclaimer: str = "Evaluated against current run candidates only. Does not assert uniqueness against existing database records."


class LinkStatusEnum(StrEnum):
    """Link verification outcome classification."""

    VERIFIED = "verified"
    REDIRECTED = "redirected"
    INFORMATION_ONLY = "information_only"
    TEMPORARILY_UNAVAILABLE = "temporarily_unavailable"
    ACCESS_DENIED = "access_denied"
    RATE_LIMITED = "rate_limited"
    BROKEN = "broken"
    UNVERIFIED = "unverified"


class LinkVerificationResult(BaseModel):
    """Result of safe outbound link probe."""

    url: str
    link_status: LinkStatusEnum
    http_status_code: int | None = None
    final_url: str | None = None
    response_time_ms: float = 0.0
    notes: str | None = None


class DryRunCandidateResult(BaseModel):
    """Candidate scheme with associated validation, duplicate, and link verification records."""

    scheme: CandidateScheme
    validation: SchemeValidationReport
    duplicate_check: DuplicateCheckResult
    information_link_verification: LinkVerificationResult | None = None
    application_link_verification: LinkVerificationResult | None = None


class DryRunRequest(BaseModel):
    """Payload to initiate a dry-run agent pipeline extraction."""

    url: str = Field(description="Public government source URL to fetch and process")
    force_mock_llm: bool = Field(default=False, description="Explicitly use synthetic Mock LLM provider")
    html_content_override: str | None = Field(default=None, description="Optional raw HTML content for synthetic testing")


class DryRunReport(BaseModel):
    """Complete structured dry-run report. Does NOT write to any database."""

    run_id: str | None = None
    source_url: str
    fetch_outcome: FetchResult
    page_title: str | None = None
    extracted_candidates_count: int = 0
    candidate_schemes: list[DryRunCandidateResult] = Field(default_factory=list)
    llm_provider_used: str
    llm_model_used: str
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
    pipeline_duration_ms: float = 0.0
    database_operations_performed: str = "NONE (All database INSERT/UPDATE/DELETE strictly prohibited in Phase 2A)"
    timestamp: datetime = Field(default_factory=get_utc_now)
    run_summary: Optional["RunSummary"] = None


class ReviewItemPriority(StrEnum):
    """Priority level for review queue items."""

    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class ReviewItemStatus(StrEnum):
    """Resolution state for review queue items."""

    PENDING = "PENDING"
    UNDER_REVIEW = "UNDER_REVIEW"
    RESOLVED = "RESOLVED"
    DISMISSED = "DISMISSED"


class ReviewItem(BaseModel):
    """Individual item routed to human administrator review queue."""

    item_id: str
    run_id: str
    entity_type: str  # 'scheme_candidate', 'outbound_link', 'duplicate_candidate'
    entity_title: str
    source_url: str
    reason: str
    priority: ReviewItemPriority
    evidence: str | None = None
    status: ReviewItemStatus = ReviewItemStatus.PENDING
    created_at: datetime = Field(default_factory=get_utc_now)
    resolved_at: datetime | None = None
    resolved_by: str | None = None
    resolution_notes: str | None = None


class ReviewQueueStats(BaseModel):
    """Aggregate statistics for review queue items."""

    total_items: int = 0
    pending_items: int = 0
    resolved_items: int = 0
    critical_items: int = 0
    high_items: int = 0


class RunSummary(BaseModel):
    """Specification Appendix B standardized Minimum Run Summary."""

    run_id: str
    start_time: datetime
    end_time: datetime | None = None
    trigger: str = "manual_dry_run"  # manual_dry_run, scheduled_cadence, cli_probe
    policy_version: str = "1.0.0-phase2b"
    config_version: str = "2026.10.28-v1"
    sources_enabled: int = 0
    sources_disabled: int = 0
    urls_discovered: int = 0
    pages_fetched: int = 0
    pages_unchanged: int = 0
    pages_failed: int = 0
    extraction_attempts: int = 0
    extraction_successes: int = 0
    records_inserted: int = 0  # Strictly 0 in Zero-DB-Mutation mode
    records_updated: int = 0   # Strictly 0 in Zero-DB-Mutation mode
    records_unchanged: int = 0
    duplicates_merged: int = 0
    duplicates_queued: int = 0
    records_verified: int = 0
    records_pending: int = 0
    records_rejected: int = 0
    links_valid: int = 0
    links_redirected: int = 0
    links_broken: int = 0
    links_blocked: int = 0
    status_changes: int = 0
    retries: int = 0
    database_failures: int = 0
    top_error_categories: dict[str, int] = Field(default_factory=dict)
    next_scheduled_run: datetime | None = None
    high_priority_review_items: list[str] = Field(default_factory=list)


class DatabaseContractInspection(BaseModel):
    """Read-only schema verification report demonstrating 30-column alignment."""

    database_name: str
    schemes_table_exists: bool
    categories_table_exists: bool
    schemes_columns_count: int
    categories_columns_count: int
    missing_columns: list[str] = Field(default_factory=list)
    extra_columns: list[str] = Field(default_factory=list)
    zero_mutation_guarantee: str = "ENFORCED (0 writes permitted)"
    adapter_ready_for_dry_run: bool = True


class StagedSchemeResponse(BaseModel):
    id: int
    run_id: str
    source_id: str
    source_url: str
    title: str
    description: str
    department: str | None = None
    type: str = "scheme"
    category_id: int | None = None
    category_name: str | None = None
    state_applicability: str | None = "All India"
    benefits: list[str] = Field(default_factory=list)
    required_documents: list[str] = Field(default_factory=list)
    eligibility_rules: dict[str, Any] = Field(default_factory=dict)
    max_loan_amount: float | None = None
    official_application_url: str | None = None
    official_information_url: str | None = None
    validation_status: str = "valid"
    validation_score: float = 1.0
    validation_issues: list[Any] = Field(default_factory=list)
    link_status: str = "unverified"
    ingestion_status: str = "PENDING_REVIEW"
    promoted_to_scheme_id: int | None = None
    extracted_at: datetime | None = None
    reviewed_by: str | None = None
    reviewed_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class PromotionResponse(BaseModel):
    status: str
    message: str
    staged_id: int
    promoted_scheme_id: int
    scheme_title: str


DryRunReport.model_rebuild()

