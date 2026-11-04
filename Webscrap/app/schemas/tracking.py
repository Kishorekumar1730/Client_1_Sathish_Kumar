"""Pydantic schemas for AI-Powered Government Scheme & Loan Application Tracking."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# Citizen Authentication Schemas
class CitizenRegister(BaseModel):
    email: str = Field(..., pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", description="Citizen email address")
    password: str = Field(..., min_length=6, description="Citizen password")
    full_name: str = Field(..., min_length=2, description="Citizen full legal name")
    phone: str | None = Field(default=None, pattern=r"^[0-9]{10}$", description="10-digit mobile number")
    state: str | None = None
    district: str | None = None

    model_config = ConfigDict(extra="ignore")


class CitizenLogin(BaseModel):
    email: str = Field(..., pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", description="Citizen email address")
    password: str

    model_config = ConfigDict(extra="ignore")


class CitizenResponse(BaseModel):
    id: int
    email: str
    full_name: str
    phone: str | None = None
    state: str | None = None
    district: str | None = None
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


# Timeline Event Schemas
class TimelineEventResponse(BaseModel):
    id: int
    application_id: int
    event_type: str
    previous_status: str | None = None
    new_status: str | None = None
    source: str
    verification_level: str
    event_timestamp: datetime
    actor: str
    notes: str | None = None
    evidence_reference: str | None = None

    model_config = ConfigDict(from_attributes=True)


# Reminder Schemas
class ReminderCreate(BaseModel):
    action_type: str = Field(default="DEADLINE", description="DEADLINE, PENDING_DOCUMENT, or FOLLOW_UP")
    title: str = Field(..., min_length=2)
    description: str | None = None
    due_date: datetime
    reminder_channel: str = Field(default="IN_APP", description="IN_APP, EMAIL, or SMS")

    model_config = ConfigDict(extra="ignore")


class ReminderResponse(BaseModel):
    id: int
    application_id: int
    action_type: str
    title: str
    description: str | None = None
    due_date: datetime
    is_completed: bool
    reminder_channel: str
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


# Tracked Application Schemas
class TrackedApplicationCreate(BaseModel):
    scheme_id: int = Field(..., description="ID of the scheme or loan to track")
    user_notes: str | None = None

    model_config = ConfigDict(extra="ignore")


class TrackedApplicationUpdate(BaseModel):
    status: str | None = None
    verification_level: str | None = None
    external_reference_number: str | None = None
    user_reported_submission_date: datetime | None = None
    user_notes: str | None = None
    next_action: str | None = None
    next_action_deadline: datetime | None = None
    reason_or_notes: str | None = Field(default=None, description="Reason or context for the status update")

    model_config = ConfigDict(extra="ignore")


class PortalLaunchResponse(BaseModel):
    application_id: int
    scheme_id: int
    scheme_title: str
    target_portal_url: str
    official_provider: str
    tracking_limitations: str
    launched_at: datetime
    return_guidance: str

    model_config = ConfigDict(extra="ignore")


class TrackedApplicationResponse(BaseModel):
    id: int
    user_id: int
    scheme_id: int
    scheme_title: str
    scheme_type: str
    department: str | None = None
    category: str | None = None
    official_application_url: str | None = None
    official_information_url: str | None = None
    external_reference_number: str | None = None
    status: str
    verification_level: str
    tracking_method: str
    initiated_at: datetime
    user_reported_submission_date: datetime | None = None
    verified_submission_date: datetime | None = None
    last_provider_status: str | None = None
    last_synchronized_at: datetime | None = None
    next_action: str | None = None
    next_action_deadline: datetime | None = None
    user_notes: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    timeline_events: list[TimelineEventResponse] = Field(default_factory=list)
    reminders: list[ReminderResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class TrackingSummaryResponse(BaseModel):
    total_tracked: int
    not_started: int
    in_progress: int
    submitted: int
    under_review: int
    additional_info_required: int
    documents_pending: int
    approved: int
    rejected: int
    disbursed_or_benefit_received: int
    action_required: int
    upcoming_deadlines_count: int

    model_config = ConfigDict(extra="ignore")


# AI Assistant Schemas
class AssistantQueryRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=1000, description="Citizen question regarding application status")

    model_config = ConfigDict(extra="ignore")


class AssistantQueryResponse(BaseModel):
    answer: str
    context_summary: str
    evidence_sources: list[str] = Field(default_factory=list)
    suggested_next_steps: list[str] = Field(default_factory=list)
    verification_advisory: str

    model_config = ConfigDict(extra="ignore")


# Provider Capability Schemas
class ProviderCapabilityResponse(BaseModel):
    id: int
    provider_code: str
    provider_name: str
    supported_methods: list[str] = Field(default_factory=list)
    official_portal_url: str
    documentation_url: str | None = None
    is_active: bool
    polling_interval_minutes: int
    last_sync_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
