"""Service layer for Government Scheme & Loan Application Tracking.

Enforces:
- Controlled lifecycle state transitions
- Verification level assignments
- Append-only event auditing
- IDOR security and user isolation
- Portal launch context preservation
"""

from datetime import UTC, datetime
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.db.models import (
    ApplicationReminder,
    ApplicationTimelineEvent,
    ProviderIntegrationCapability,
    Scheme,
    TrackedApplication,
    User,
)
from app.schemas.tracking import (
    ReminderCreate,
    TrackedApplicationCreate,
    TrackedApplicationUpdate,
)

# Controlled Lifecycle Statuses (Section 5)
LIFECYCLE_STATUSES: set[str] = {
    "NOT_STARTED",
    "APPLICATION_IN_PROGRESS",
    "SUBMITTED",
    "UNDER_REVIEW",
    "ADDITIONAL_INFORMATION_REQUIRED",
    "DOCUMENTS_PENDING",
    "APPROVED",
    "REJECTED",
    "DISBURSED_OR_BENEFIT_RECEIVED",
    "WITHDRAWN_OR_CLOSED",
}

# Controlled Verification Levels (Section 5.2)
VERIFICATION_LEVELS: set[str] = {
    "OFFICIAL_API_VERIFIED",
    "OFFICIAL_WEBHOOK_VERIFIED",
    "AUTHORIZED_INTEGRATION_VERIFIED",
    "OFFICIAL_DOCUMENT_VERIFIED",
    "USER_CONFIRMED",
    "AI_SUGGESTED_UNCONFIRMED",
    "PENDING_VERIFICATION",
    "VERIFICATION_FAILED",
}

# Realistic Transition Graph (Section 5.1)
# Flexible to account for government workflows skipping or repeating stages
VALID_TRANSITIONS: dict[str, set[str]] = {
    "NOT_STARTED": {
        "NOT_STARTED",
        "APPLICATION_IN_PROGRESS",
        "SUBMITTED",
        "WITHDRAWN_OR_CLOSED",
    },
    "APPLICATION_IN_PROGRESS": {
        "APPLICATION_IN_PROGRESS",
        "SUBMITTED",
        "DOCUMENTS_PENDING",
        "WITHDRAWN_OR_CLOSED",
    },
    "SUBMITTED": {
        "SUBMITTED",
        "UNDER_REVIEW",
        "ADDITIONAL_INFORMATION_REQUIRED",
        "DOCUMENTS_PENDING",
        "APPROVED",
        "REJECTED",
        "WITHDRAWN_OR_CLOSED",
    },
    "UNDER_REVIEW": {
        "UNDER_REVIEW",
        "ADDITIONAL_INFORMATION_REQUIRED",
        "DOCUMENTS_PENDING",
        "APPROVED",
        "REJECTED",
        "DISBURSED_OR_BENEFIT_RECEIVED",
        "WITHDRAWN_OR_CLOSED",
    },
    "ADDITIONAL_INFORMATION_REQUIRED": {
        "ADDITIONAL_INFORMATION_REQUIRED",
        "UNDER_REVIEW",
        "SUBMITTED",
        "DOCUMENTS_PENDING",
        "WITHDRAWN_OR_CLOSED",
    },
    "DOCUMENTS_PENDING": {
        "DOCUMENTS_PENDING",
        "UNDER_REVIEW",
        "SUBMITTED",
        "ADDITIONAL_INFORMATION_REQUIRED",
        "WITHDRAWN_OR_CLOSED",
    },
    "APPROVED": {
        "APPROVED",
        "DISBURSED_OR_BENEFIT_RECEIVED",
        "UNDER_REVIEW",  # Re-scrutiny/audit edge cases
        "WITHDRAWN_OR_CLOSED",
    },
    "REJECTED": {
        "REJECTED",
        "UNDER_REVIEW",  # Re-appeal/grievance edge cases
        "APPLICATION_IN_PROGRESS",  # Re-apply
        "WITHDRAWN_OR_CLOSED",
    },
    "DISBURSED_OR_BENEFIT_RECEIVED": {
        "DISBURSED_OR_BENEFIT_RECEIVED",
        "WITHDRAWN_OR_CLOSED",
    },
    "WITHDRAWN_OR_CLOSED": {
        "WITHDRAWN_OR_CLOSED",
        "APPLICATION_IN_PROGRESS",  # Reopening when permitted
        "NOT_STARTED",
    },
}


class TrackingService:
    """Business logic for application tracking, audit timelines, and portal launches."""

    @staticmethod
    def get_user_application(
        db: Session,
        application_id: int,
        user_id: int,
        is_admin: bool = False,
    ) -> TrackedApplication:
        """Fetch tracking record strictly enforcing ownership to prevent IDOR vulnerabilities."""
        query = (
            db.query(TrackedApplication)
            .options(
                joinedload(TrackedApplication.scheme),
                joinedload(TrackedApplication.timeline_events),
                joinedload(TrackedApplication.reminders),
            )
            .filter(TrackedApplication.id == application_id)
        )

        if not is_admin:
            query = query.filter(TrackedApplication.user_id == user_id)

        application = query.first()
        if not application:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Application tracking record not found or access denied.",
            )
        return application

    @staticmethod
    def start_or_resume_tracking(
        db: Session,
        user: User,
        data: TrackedApplicationCreate,
    ) -> tuple[TrackedApplication, bool]:
        """Start tracking a scheme or resume existing record without duplicate creation.

        Returns (application, is_resumed).
        """
        # 1. Verify target scheme exists and is active
        scheme = db.query(Scheme).filter(Scheme.id == data.scheme_id, Scheme.is_active).first()
        if not scheme:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Target scheme or loan does not exist or is inactive.",
            )

        # 2. Duplicate detection check (Section 4.1)
        existing = (
            db.query(TrackedApplication)
            .filter(
                TrackedApplication.user_id == user.id,
                TrackedApplication.scheme_id == scheme.id,
                TrackedApplication.status != "WITHDRAWN_OR_CLOSED",
            )
            .first()
        )
        if existing:
            # Record resume audit event
            TrackingService.record_event(
                db=db,
                application_id=existing.id,
                event_type="TRACKING_RESUMED",
                previous_status=existing.status,
                new_status=existing.status,
                source="USER",
                verification_level=existing.verification_level,
                actor=user.full_name,
                notes="Citizen resumed existing tracking journey.",
            )
            return existing, True

        # 3. Create fresh tracking record with status NOT_STARTED
        new_app = TrackedApplication(
            user_id=user.id,
            scheme_id=scheme.id,
            status="NOT_STARTED",
            verification_level="PENDING_VERIFICATION",
            tracking_method="USER_ASSISTED",
            user_notes=data.user_notes,
            next_action=f"Review official eligibility guidelines for {scheme.title}",
        )
        db.add(new_app)
        db.commit()
        db.refresh(new_app)

        # 4. Append initial timeline event
        TrackingService.record_event(
            db=db,
            application_id=new_app.id,
            event_type="TRACKING_CREATED",
            previous_status=None,
            new_status="NOT_STARTED",
            source="GOVSCHEMES_SYSTEM",
            verification_level="USER_CONFIRMED",
            actor=user.full_name,
            notes=f"Application tracking initialized for {scheme.title}.",
        )

        return new_app, False

    @staticmethod
    def launch_external_portal(
        db: Session,
        application_id: int,
        user: User,
    ) -> dict[str, Any]:
        """Log official portal launch, advance lifecycle to IN_PROGRESS, and preserve return context."""
        app = TrackingService.get_user_application(db, application_id, user.id)
        scheme = app.scheme

        target_url = (
            scheme.official_application_url
            or scheme.official_url
            or scheme.official_information_url
            or "https://www.myscheme.gov.in"
        )

        # Advance state to APPLICATION_IN_PROGRESS if currently NOT_STARTED
        if app.status == "NOT_STARTED":
            old_status = app.status
            app.status = "APPLICATION_IN_PROGRESS"
            app.next_action = "Complete external portal form and obtain application reference number"
            db.commit()

            TrackingService.record_event(
                db=db,
                application_id=app.id,
                event_type="PORTAL_LAUNCHED",
                previous_status=old_status,
                new_status="APPLICATION_IN_PROGRESS",
                source="USER",
                verification_level="USER_CONFIRMED",
                actor=user.full_name,
                notes=f"Citizen navigated to external portal at {target_url}",
                evidence_reference=target_url,
            )
        else:
            TrackingService.record_event(
                db=db,
                application_id=app.id,
                event_type="PORTAL_REVISITED",
                previous_status=app.status,
                new_status=app.status,
                source="USER",
                verification_level=app.verification_level,
                actor=user.full_name,
                notes=f"Citizen reopened external portal link {target_url}",
                evidence_reference=target_url,
            )

        return {
            "application_id": app.id,
            "scheme_id": scheme.id,
            "scheme_title": scheme.title,
            "target_portal_url": target_url,
            "official_provider": scheme.department or scheme.source_name or "Government Department",
            "tracking_limitations": (
                "External government and bank portals operate under independent sovereign infrastructure. "
                "GovSchemes provides assisted tracking and does not automate or submit forms on your behalf without direct authorization."
            ),
            "launched_at": datetime.now(UTC),
            "return_guidance": (
                "After completing your application on the official portal, return here to record your Application Reference Number, "
                "submission date, and receive automated milestone reminders."
            ),
        }

    @staticmethod
    def update_application_status(
        db: Session,
        application_id: int,
        user: User,
        data: TrackedApplicationUpdate,
        actor_name: str | None = None,
        is_admin: bool = False,
    ) -> TrackedApplication:
        """Apply validated status update, enforce transition matrix, and log immutable timeline event."""
        app = TrackingService.get_user_application(db, application_id, user.id, is_admin=is_admin)
        old_status = app.status
        actor = actor_name or user.full_name

        # 1. Status Transition Validation
        if data.status and data.status != old_status:
            if data.status not in LIFECYCLE_STATUSES:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid lifecycle status '{data.status}'. Allowed: {sorted(LIFECYCLE_STATUSES)}",
                )

            allowed_targets = VALID_TRANSITIONS.get(old_status, set())
            if data.status not in allowed_targets:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Disallowed status transition from '{old_status}' to '{data.status}'.",
                )

            # Prevent unverified terminal transitions without reason/evidence
            if data.status in ("APPROVED", "DISBURSED_OR_BENEFIT_RECEIVED", "REJECTED") and not data.reason_or_notes:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Consequential transition to '{data.status}' requires an explanatory reason or reference notes.",
                )

            app.status = data.status

        # 2. Verification Level Handling
        if data.verification_level:
            if data.verification_level not in VERIFICATION_LEVELS:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid verification level '{data.verification_level}'. Allowed: {sorted(VERIFICATION_LEVELS)}",
                )
            # Citizens can only claim USER_CONFIRMED or PENDING_VERIFICATION unless admin
            if not is_admin and data.verification_level in (
                "OFFICIAL_API_VERIFIED",
                "OFFICIAL_WEBHOOK_VERIFIED",
                "AUTHORIZED_INTEGRATION_VERIFIED",
            ):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Citizen cannot self-assign official government API or statutory verification levels.",
                )
            app.verification_level = data.verification_level
        elif data.status and data.status != old_status:
            # Default to USER_CONFIRMED when updated by citizen
            app.verification_level = "USER_CONFIRMED"

        # 3. External Reference Number
        if data.external_reference_number is not None:
            clean_ref = data.external_reference_number.strip()
            if clean_ref != (app.external_reference_number or ""):
                app.external_reference_number = clean_ref
                TrackingService.record_event(
                    db=db,
                    application_id=app.id,
                    event_type="REFERENCE_NUMBER_RECORDED",
                    previous_status=app.status,
                    new_status=app.status,
                    source="USER",
                    verification_level=app.verification_level,
                    actor=actor,
                    notes=f"Application reference number updated to: {clean_ref}",
                )

        # 4. Dates & Notes
        if data.user_reported_submission_date is not None:
            app.user_reported_submission_date = data.user_reported_submission_date
            if app.status in ("NOT_STARTED", "APPLICATION_IN_PROGRESS"):
                app.status = "SUBMITTED"

        if data.user_notes is not None:
            app.user_notes = data.user_notes

        if data.next_action is not None:
            app.next_action = data.next_action

        if data.next_action_deadline is not None:
            app.next_action_deadline = data.next_action_deadline

        db.commit()
        db.refresh(app)

        # 5. Log STATUS_CHANGED event if status actually changed
        if data.status and data.status != old_status:
            TrackingService.record_event(
                db=db,
                application_id=app.id,
                event_type="STATUS_CHANGED",
                previous_status=old_status,
                new_status=app.status,
                source="ADMIN" if is_admin else "USER",
                verification_level=app.verification_level,
                actor=actor,
                notes=data.reason_or_notes or f"Application status updated from {old_status} to {app.status}.",
            )

        return app

    @staticmethod
    def record_event(
        db: Session,
        application_id: int,
        event_type: str,
        previous_status: str | None,
        new_status: str | None,
        source: str,
        verification_level: str,
        actor: str,
        notes: str | None = None,
        evidence_reference: str | None = None,
    ) -> ApplicationTimelineEvent:
        """Create an append-only timeline event in the immutable audit log."""
        event = ApplicationTimelineEvent(
            application_id=application_id,
            event_type=event_type,
            previous_status=previous_status,
            new_status=new_status,
            source=source,
            verification_level=verification_level,
            actor=actor,
            notes=notes,
            evidence_reference=evidence_reference,
            event_timestamp=datetime.now(UTC),
        )
        db.add(event)
        db.commit()
        db.refresh(event)
        return event

    @staticmethod
    def add_reminder(
        db: Session,
        application_id: int,
        user: User,
        data: ReminderCreate,
    ) -> ApplicationReminder:
        """Schedule a follow-up action or deadline reminder for an application."""
        app = TrackingService.get_user_application(db, application_id, user.id)

        reminder = ApplicationReminder(
            application_id=app.id,
            action_type=data.action_type,
            title=data.title,
            description=data.description,
            due_date=data.due_date,
            reminder_channel=data.reminder_channel,
        )
        db.add(reminder)

        # Update next action on the application if appropriate
        if not app.next_action_deadline or data.due_date < app.next_action_deadline:
            app.next_action = data.title
            app.next_action_deadline = data.due_date

        db.commit()
        db.refresh(reminder)

        TrackingService.record_event(
            db=db,
            application_id=app.id,
            event_type="REMINDER_SCHEDULED",
            previous_status=app.status,
            new_status=app.status,
            source="USER",
            verification_level=app.verification_level,
            actor=user.full_name,
            notes=f"Reminder scheduled: '{data.title}' due {data.due_date.isoformat()}",
        )

        return reminder

    @staticmethod
    def get_user_summary(db: Session, user_id: int) -> dict[str, int]:
        """Aggregate dynamic tracking statistics directly from database records."""
        base_query = db.query(TrackedApplication).filter(TrackedApplication.user_id == user_id)

        total = base_query.count()
        not_started = base_query.filter(TrackedApplication.status == "NOT_STARTED").count()
        in_progress = base_query.filter(TrackedApplication.status == "APPLICATION_IN_PROGRESS").count()
        submitted = base_query.filter(TrackedApplication.status == "SUBMITTED").count()
        under_review = base_query.filter(TrackedApplication.status == "UNDER_REVIEW").count()
        add_info = base_query.filter(TrackedApplication.status == "ADDITIONAL_INFORMATION_REQUIRED").count()
        docs_pending = base_query.filter(TrackedApplication.status == "DOCUMENTS_PENDING").count()
        approved = base_query.filter(TrackedApplication.status == "APPROVED").count()
        rejected = base_query.filter(TrackedApplication.status == "REJECTED").count()
        disbursed = base_query.filter(TrackedApplication.status == "DISBURSED_OR_BENEFIT_RECEIVED").count()

        # Action required: documents pending, additional info required, or overdue deadlines
        now = datetime.now(UTC)
        action_required = (
            base_query.filter(
                (TrackedApplication.status.in_(["ADDITIONAL_INFORMATION_REQUIRED", "DOCUMENTS_PENDING"]))
                | ((TrackedApplication.next_action_deadline.isnot(None)) & (TrackedApplication.next_action_deadline <= now))
            ).count()
        )

        upcoming_deadlines = (
            db.query(ApplicationReminder)
            .join(TrackedApplication, ApplicationReminder.application_id == TrackedApplication.id)
            .filter(
                TrackedApplication.user_id == user_id,
                ApplicationReminder.is_completed.is_(False),
                ApplicationReminder.due_date >= now,
            )
            .count()
        )

        return {
            "total_tracked": total,
            "not_started": not_started,
            "in_progress": in_progress,
            "submitted": submitted,
            "under_review": under_review,
            "additional_info_required": add_info,
            "documents_pending": docs_pending,
            "approved": approved,
            "rejected": rejected,
            "disbursed_or_benefit_received": disbursed,
            "action_required": action_required,
            "upcoming_deadlines_count": upcoming_deadlines,
        }

    @staticmethod
    def get_provider_capabilities(db: Session) -> list[ProviderIntegrationCapability]:
        """Retrieve operational capability registry for external government and lending portals."""
        capabilities = db.query(ProviderIntegrationCapability).filter(ProviderIntegrationCapability.is_active).all()
        if not capabilities:
            # Seed standard documented Indian public portals if table empty
            seed_providers = [
                ProviderIntegrationCapability(
                    provider_code="MYSCHEME",
                    provider_name="myScheme National Portal",
                    supported_methods=["METHOD_E_USER_ASSISTED", "METHOD_D_BROWSER_ASSISTED"],
                    official_portal_url="https://www.myscheme.gov.in",
                    documentation_url="https://www.myscheme.gov.in/about",
                    is_active=True,
                    polling_interval_minutes=1440,
                ),
                ProviderIntegrationCapability(
                    provider_code="JANSAMARTH",
                    provider_name="JanSamarth National Portal for Credit Linked Govt Schemes",
                    supported_methods=["METHOD_E_USER_ASSISTED", "METHOD_C_AUTHORIZED_INQUIRY"],
                    official_portal_url="https://www.jansamarth.in",
                    documentation_url="https://www.jansamarth.in/terms-and-conditions",
                    is_active=True,
                    polling_interval_minutes=720,
                ),
                ProviderIntegrationCapability(
                    provider_code="NSP",
                    provider_name="National Scholarship Portal (NSP)",
                    supported_methods=["METHOD_E_USER_ASSISTED", "METHOD_D_BROWSER_ASSISTED"],
                    official_portal_url="https://scholarships.gov.in",
                    documentation_url="https://scholarships.gov.in/page?action=aboutUs",
                    is_active=True,
                    polling_interval_minutes=1440,
                ),
                ProviderIntegrationCapability(
                    provider_code="PMKISAN",
                    provider_name="PM-KISAN Samman Nidhi Portal",
                    supported_methods=["METHOD_E_USER_ASSISTED", "METHOD_C_AUTHORIZED_INQUIRY"],
                    official_portal_url="https://pmkisan.gov.in",
                    documentation_url="https://pmkisan.gov.in",
                    is_active=True,
                    polling_interval_minutes=720,
                ),
                ProviderIntegrationCapability(
                    provider_code="ESHRAM",
                    provider_name="e-Shram National Database Portal",
                    supported_methods=["METHOD_E_USER_ASSISTED", "METHOD_D_BROWSER_ASSISTED"],
                    official_portal_url="https://eshram.gov.in",
                    documentation_url="https://eshram.gov.in",
                    is_active=True,
                    polling_interval_minutes=1440,
                ),
                ProviderIntegrationCapability(
                    provider_code="PMAY_URBAN",
                    provider_name="Pradhan Mantri Awas Yojana (Urban)",
                    supported_methods=["METHOD_E_USER_ASSISTED", "METHOD_C_AUTHORIZED_INQUIRY"],
                    official_portal_url="https://pmaymis.gov.in",
                    documentation_url="https://pmaymis.gov.in",
                    is_active=True,
                    polling_interval_minutes=1440,
                ),
                ProviderIntegrationCapability(
                    provider_code="MUDRA",
                    provider_name="Pradhan Mantri MUDRA Yojana Portal",
                    supported_methods=["METHOD_E_USER_ASSISTED", "METHOD_D_BROWSER_ASSISTED"],
                    official_portal_url="https://www.mudra.org.in",
                    documentation_url="https://www.mudra.org.in",
                    is_active=True,
                    polling_interval_minutes=720,
                ),
            ]
            db.add_all(seed_providers)
            db.commit()
            capabilities = seed_providers

        return capabilities
