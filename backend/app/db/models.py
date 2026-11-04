import enum

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.database import Base


class ApplicationType(enum.StrEnum):
    direct_apply = "direct_apply"
    onsite_enquiry = "onsite_enquiry"


class AdminUser(Base):
    __tablename__ = "admin_users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class User(Base):
    """Citizen user account for application tracking and profile management."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=True)
    state = Column(String(100), nullable=True)
    district = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    tracked_applications = relationship("TrackedApplication", back_populates="user", cascade="all, delete-orphan")


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    schemes = relationship("Scheme", back_populates="category_ref")


class Scheme(Base):
    __tablename__ = "schemes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), index=True, nullable=False)
    type = Column(String(50), index=True, default="scheme")  # 'scheme' or 'loan'
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    department = Column(String(255), nullable=True)

    # Location constraints
    state_applicability = Column(String(100), nullable=True)
    district_applicability = Column(String(100), nullable=True)

    description = Column(Text, nullable=False)
    benefits = Column(JSON, nullable=True)  # List of strings or structured data
    required_documents = Column(JSON, nullable=True)

    # Application details
    application_type = Column(String(50), default=ApplicationType.onsite_enquiry.value)
    official_url = Column(String(500), nullable=True)
    is_direct_apply = Column(Boolean, default=False)

    # Financial details
    max_loan_amount = Column(Float, nullable=True)

    # Extensible Eligibility Rules using JSONB
    eligibility_rules = Column(JSON, nullable=True, server_default='{}')

    # Government Data Provenance & Link Verification
    source_name = Column(String(255), nullable=True)
    source_url = Column(String(500), nullable=True)
    last_verified_at = Column(DateTime(timezone=True), nullable=True)

    # Official URL Verification Fields
    official_information_url = Column(String(500), nullable=True)
    official_application_url = Column(String(500), nullable=True)
    link_status = Column(String(50), index=True, nullable=True)
    last_checked_at = Column(DateTime(timezone=True), nullable=True)
    final_redirect_url = Column(String(500), nullable=True)
    verification_notes = Column(Text, nullable=True)

    # Intelligence, Aliases and Provenance
    aliases = Column(JSON, nullable=True, default=list)
    jurisdiction = Column(String(100), nullable=True, default="Central")
    source_excerpt = Column(Text, nullable=True)

    is_active = Column(Boolean, index=True, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    category_ref = relationship("Category", back_populates="schemes")
    enquiries = relationship("Enquiry", back_populates="scheme")
    tracked_applications = relationship("TrackedApplication", back_populates="scheme")

    @property
    def category(self) -> str:
        return self.category_ref.name if self.category_ref else "General"

    @property
    def key_benefit(self) -> str:
        if self.benefits and isinstance(self.benefits, list) and len(self.benefits) > 0:
            return str(self.benefits[0])
        return "See official details."


class Enquiry(Base):
    __tablename__ = "enquiries"

    id = Column(Integer, primary_key=True, index=True)
    scheme_id = Column(Integer, ForeignKey("schemes.id"))

    # User Profile Data snapshot at time of enquiry
    full_name = Column(String(255), nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(50), nullable=True)
    state = Column(String(100), nullable=True)
    district = Column(String(100), nullable=True)
    annual_income = Column(Float, nullable=False)
    social_category = Column(String(100), nullable=True)
    occupation = Column(String(100), nullable=True)

    # Additional enquiry details
    loan_amount_requested = Column(Float, nullable=True)
    contact_phone = Column(String(20), nullable=True)
    contact_email = Column(String(255), nullable=True)
    additional_notes = Column(Text, nullable=True)
    status = Column(String(50), index=True, default="pending")

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    scheme = relationship("Scheme", back_populates="enquiries")


class TrackedApplication(Base):
    """Core tracking entity tying a citizen to an official government scheme or loan application."""

    __tablename__ = "tracked_applications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    scheme_id = Column(Integer, ForeignKey("schemes.id"), nullable=False, index=True)
    external_reference_number = Column(String(100), nullable=True, index=True)
    status = Column(String(50), default="NOT_STARTED", index=True, nullable=False)
    verification_level = Column(String(50), default="PENDING_VERIFICATION", index=True, nullable=False)
    tracking_method = Column(String(50), default="USER_ASSISTED", nullable=False)

    initiated_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    user_reported_submission_date = Column(DateTime(timezone=True), nullable=True)
    verified_submission_date = Column(DateTime(timezone=True), nullable=True)
    last_provider_status = Column(String(100), nullable=True)
    last_synchronized_at = Column(DateTime(timezone=True), nullable=True)
    next_action = Column(String(255), nullable=True)
    next_action_deadline = Column(DateTime(timezone=True), nullable=True)
    user_notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="tracked_applications")
    scheme = relationship("Scheme", back_populates="tracked_applications")
    timeline_events = relationship(
        "ApplicationTimelineEvent",
        back_populates="application",
        cascade="all, delete-orphan",
        order_by="ApplicationTimelineEvent.event_timestamp.desc()",
    )
    reminders = relationship(
        "ApplicationReminder",
        back_populates="application",
        cascade="all, delete-orphan",
    )


class ApplicationTimelineEvent(Base):
    """Append-only chronological audit log of application lifecycle and verification events."""

    __tablename__ = "application_timeline_events"

    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("tracked_applications.id"), nullable=False, index=True)
    event_type = Column(String(100), nullable=False)  # TRACKING_CREATED, PORTAL_OPENED, SUBMISSION_REPORTED, STATUS_CHANGED, etc.
    previous_status = Column(String(50), nullable=True)
    new_status = Column(String(50), nullable=True)
    source = Column(String(100), default="USER")  # USER, SYSTEM, OFFICIAL_PORTAL, AI_ASSISTANT
    verification_level = Column(String(50), default="USER_CONFIRMED")
    event_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    actor = Column(String(100), default="Citizen User")
    notes = Column(Text, nullable=True)
    evidence_reference = Column(String(500), nullable=True)

    application = relationship("TrackedApplication", back_populates="timeline_events")


class ApplicationReminder(Base):
    """Reminders and pending actions for citizen application milestones."""

    __tablename__ = "application_reminders"

    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("tracked_applications.id"), nullable=False, index=True)
    action_type = Column(String(50), default="DEADLINE")  # DEADLINE, PENDING_DOCUMENT, FOLLOW_UP
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    due_date = Column(DateTime(timezone=True), nullable=False)
    is_completed = Column(Boolean, default=False)
    reminder_channel = Column(String(50), default="IN_APP")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    application = relationship("TrackedApplication", back_populates="reminders")


class ProviderIntegrationCapability(Base):
    """Operational capability registry for external government and lending portals."""

    __tablename__ = "provider_integration_capabilities"

    id = Column(Integer, primary_key=True, index=True)
    provider_code = Column(String(50), unique=True, index=True, nullable=False)
    provider_name = Column(String(150), nullable=False)
    supported_methods = Column(JSON, default=list)  # e.g. ["METHOD_E_USER_ASSISTED", "METHOD_D_BROWSER_ASSISTED"]
    official_portal_url = Column(String(500), nullable=False)
    documentation_url = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True)
    polling_interval_minutes = Column(Integer, default=1440)
    last_sync_at = Column(DateTime(timezone=True), nullable=True)


class StagedScheme(Base):
    """Staged candidate government schemes and loans discovered by AI agent pending review/promotion."""

    __tablename__ = "staged_schemes"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(String(64), index=True, nullable=False)
    source_id = Column(String(64), index=True, nullable=False)
    source_url = Column(String(500), nullable=False)
    title = Column(String(255), index=True, nullable=False)
    description = Column(Text, nullable=False)
    department = Column(String(255), nullable=True)
    type = Column(String(50), default="scheme")
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    category_name = Column(String(100), nullable=True)
    state_applicability = Column(String(100), default="All India")
    district_applicability = Column(String(100), nullable=True)
    benefits = Column(JSON, default=list)
    required_documents = Column(JSON, default=list)
    eligibility_rules = Column(JSON, default=dict)
    max_loan_amount = Column(Float, nullable=True)
    official_application_url = Column(String(500), nullable=True)
    official_information_url = Column(String(500), nullable=True)
    validation_status = Column(String(50), default="valid")
    validation_score = Column(Float, default=1.0)
    validation_issues = Column(JSON, default=list)
    link_status = Column(String(50), default="unverified")
    ingestion_status = Column(String(50), default="PENDING_REVIEW", index=True)  # PENDING_REVIEW, PROMOTED, REJECTED
    promoted_to_scheme_id = Column(Integer, ForeignKey("schemes.id"), nullable=True)
    extracted_at = Column(DateTime(timezone=True), server_default=func.now())
    reviewed_by = Column(String(100), nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    category = relationship("Category")
    promoted_scheme = relationship("Scheme")
    review_items = relationship("PersistentReviewItem", back_populates="staged_scheme")


class PersistentReviewItem(Base):
    """Persistent queue of anomalies, validation contradictions, and unverified links."""

    __tablename__ = "review_queue_items"

    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(String(64), unique=True, index=True, nullable=False)
    run_id = Column(String(64), index=True, nullable=False)
    entity_title = Column(String(255), nullable=False)
    entity_type = Column(String(50), default="scheme")
    priority = Column(String(20), default="MEDIUM", index=True)  # CRITICAL, HIGH, MEDIUM, LOW
    status = Column(String(20), default="PENDING", index=True)  # PENDING, RESOLVED, DISMISSED
    reason = Column(Text, nullable=False)
    source_url = Column(String(500), nullable=True)
    staged_scheme_id = Column(Integer, ForeignKey("staged_schemes.id"), nullable=True)
    resolved_by = Column(String(100), nullable=True)
    resolution_notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    staged_scheme = relationship("StagedScheme", back_populates="review_items")


class AgentRunHistory(Base):
    """Persistent execution telemetry and audit log for autonomous scraper runs."""

    __tablename__ = "agent_run_history"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(String(64), unique=True, index=True, nullable=False)
    trigger_type = Column(String(50), default="SCHEDULED_AUTONOMOUS", index=True)
    source_id = Column(String(64), nullable=True)
    start_time = Column(DateTime(timezone=True), server_default=func.now())
    end_time = Column(DateTime(timezone=True), nullable=True)
    duration_ms = Column(Float, default=0.0)
    status = Column(String(50), default="SUCCESS")  # SUCCESS, PARTIAL, FAILED
    portals_crawled = Column(Integer, default=0)
    schemes_extracted = Column(Integer, default=0)
    schemes_validated = Column(Integer, default=0)
    schemes_staged = Column(Integer, default=0)
    review_items_created = Column(Integer, default=0)
    errors = Column(JSON, default=list)
