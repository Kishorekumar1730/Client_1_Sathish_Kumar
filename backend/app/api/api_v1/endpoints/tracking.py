"""FastAPI endpoints for Government Scheme & Loan Application Tracking."""


from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.api import deps
from app.db.models import (
    AdminUser,
    ApplicationReminder,
    Scheme,
    TrackedApplication,
    User,
)
from app.schemas.tracking import (
    AssistantQueryRequest,
    AssistantQueryResponse,
    PortalLaunchResponse,
    ProviderCapabilityResponse,
    ReminderCreate,
    ReminderResponse,
    TimelineEventResponse,
    TrackedApplicationCreate,
    TrackedApplicationResponse,
    TrackedApplicationUpdate,
    TrackingSummaryResponse,
)
from app.services.tracking_assistant import TrackingAssistantService
from app.services.tracking_service import TrackingService

router = APIRouter()


def _format_application_response(app: TrackedApplication) -> TrackedApplicationResponse:
    """Helper to convert TrackedApplication model to detailed response DTO."""
    scheme = app.scheme
    return TrackedApplicationResponse(
        id=app.id,
        user_id=app.user_id,
        scheme_id=app.scheme_id,
        scheme_title=scheme.title if scheme else f"Scheme #{app.scheme_id}",
        scheme_type=scheme.type if scheme else "scheme",
        department=scheme.department if scheme else None,
        category=scheme.category if scheme else "General",
        official_application_url=scheme.official_application_url or scheme.official_url if scheme else None,
        official_information_url=scheme.official_information_url if scheme else None,
        external_reference_number=app.external_reference_number,
        status=app.status,
        verification_level=app.verification_level,
        tracking_method=app.tracking_method,
        initiated_at=app.initiated_at,
        user_reported_submission_date=app.user_reported_submission_date,
        verified_submission_date=app.verified_submission_date,
        last_provider_status=app.last_provider_status,
        last_synchronized_at=app.last_synchronized_at,
        next_action=app.next_action,
        next_action_deadline=app.next_action_deadline,
        user_notes=app.user_notes,
        created_at=app.created_at,
        updated_at=app.updated_at,
        timeline_events=[
            TimelineEventResponse.model_validate(ev)
            for ev in (app.timeline_events or [])
        ],
        reminders=[
            ReminderResponse.model_validate(rem)
            for rem in (app.reminders or [])
        ],
    )


@router.get("/", response_model=list[TrackedApplicationResponse])
def get_user_tracked_applications(
    status_filter: str | None = Query(None, alias="status", description="Filter by status"),
    type_filter: str | None = Query(None, alias="type", description="Filter by scheme or loan"),
    search: str | None = Query(None, description="Search by scheme title or reference number"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    """Retrieve all tracked applications for the authenticated citizen user."""
    query = (
        db.query(TrackedApplication)
        .options(
            joinedload(TrackedApplication.scheme),
            joinedload(TrackedApplication.timeline_events),
            joinedload(TrackedApplication.reminders),
        )
        .filter(TrackedApplication.user_id == current_user.id)
    )

    if status_filter:
        query = query.filter(TrackedApplication.status == status_filter.upper())

    if type_filter:
        query = query.join(Scheme).filter(Scheme.type.ilike(type_filter))

    if search:
        search_fmt = f"%{search.strip()}%"
        query = query.join(Scheme).filter(
            (Scheme.title.ilike(search_fmt))
            | (TrackedApplication.external_reference_number.ilike(search_fmt))
            | (Scheme.department.ilike(search_fmt))
        )

    applications = query.order_by(TrackedApplication.updated_at.desc()).offset(skip).limit(limit).all()
    return [_format_application_response(app) for app in applications]


@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
def start_tracking(
    data: TrackedApplicationCreate,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    """Start tracking a new scheme/loan, or return existing active record (Section 4.1)."""
    app, is_resumed = TrackingService.start_or_resume_tracking(db, current_user, data)
    return {
        "status": "success",
        "resumed": is_resumed,
        "message": "Resumed existing application tracking record." if is_resumed else "Started tracking application.",
        "application": _format_application_response(app),
    }


@router.get("/summary", response_model=TrackingSummaryResponse)
def get_tracking_summary(
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    """Retrieve dynamic tracking counts and deadline alerts for dashboard overview."""
    summary_data = TrackingService.get_user_summary(db, current_user.id)
    return TrackingSummaryResponse(**summary_data)


@router.get("/providers", response_model=list[ProviderCapabilityResponse])
def get_monitored_providers(
    db: Session = Depends(deps.get_db),
):
    """Retrieve catalog of monitored government portal capabilities (Section 6.2)."""
    providers = TrackingService.get_provider_capabilities(db)
    return [ProviderCapabilityResponse.model_validate(p) for p in providers]


@router.get("/admin/overview", response_model=dict)
def get_admin_tracking_overview(
    db: Session = Depends(deps.get_db),
    admin: AdminUser = Depends(deps.get_current_admin),
):
    """Admin-only overview of system tracking metrics and provider health (Section 13)."""
    total_apps = db.query(TrackedApplication).count()
    status_counts: dict[str, int] = {}
    for row in (
        db.query(TrackedApplication.status, func.count(TrackedApplication.id))
        .group_by(TrackedApplication.status)
        .all()
    ):
        status_counts[row[0]] = row[1]

    tier_counts: dict[str, int] = {}
    for row in (
        db.query(
            TrackedApplication.verification_level,
            func.count(TrackedApplication.id),
        )
        .group_by(TrackedApplication.verification_level)
        .all()
    ):
        tier_counts[row[0]] = row[1]

    providers = TrackingService.get_provider_capabilities(db)

    recent_apps = (
        db.query(TrackedApplication)
        .options(
            joinedload(TrackedApplication.scheme),
            joinedload(TrackedApplication.user),
        )
        .order_by(TrackedApplication.updated_at.desc())
        .limit(10)
        .all()
    )

    return {
        "total_applications": total_apps,
        "status_distribution": status_counts,
        "tier_distribution": tier_counts,
        "providers_count": len(providers),
        "recent_applications": [
            {
                "id": app.id,
                "scheme_title": app.scheme.title if app.scheme else f"Scheme #{app.scheme_id}",
                "citizen_email": app.user.email if app.user else "Citizen",
                "status": app.status,
                "verification_level": app.verification_level,
                "external_reference_number": app.external_reference_number,
                "updated_at": app.updated_at.isoformat() if app.updated_at else None,
            }
            for app in recent_apps
        ],
    }


@router.get("/{application_id}", response_model=TrackedApplicationResponse)
def get_application_details(
    application_id: int,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    """Retrieve detailed tracking record with complete append-only audit timeline."""
    app = TrackingService.get_user_application(db, application_id, current_user.id)
    return _format_application_response(app)


@router.patch("/{application_id}", response_model=TrackedApplicationResponse)
def update_application(
    application_id: int,
    data: TrackedApplicationUpdate,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    """Update application status, reference number, submission date, or user notes."""
    app = TrackingService.update_application_status(db, application_id, current_user, data)
    return _format_application_response(app)


@router.post("/{application_id}/portal-launch", response_model=PortalLaunchResponse)
def launch_portal(
    application_id: int,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    """Record official external portal navigation, advance state, and provide return instructions."""
    launch_info = TrackingService.launch_external_portal(db, application_id, current_user)
    return PortalLaunchResponse(**launch_info)


@router.get("/{application_id}/timeline", response_model=list[TimelineEventResponse])
def get_application_timeline(
    application_id: int,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    """Retrieve chronological audit timeline events for an application."""
    app = TrackingService.get_user_application(db, application_id, current_user.id)
    return [TimelineEventResponse.model_validate(ev) for ev in (app.timeline_events or [])]


@router.post("/{application_id}/reminders", response_model=ReminderResponse, status_code=status.HTTP_201_CREATED)
def create_application_reminder(
    application_id: int,
    data: ReminderCreate,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    """Schedule a deadline or document follow-up reminder."""
    reminder = TrackingService.add_reminder(db, application_id, current_user, data)
    return ReminderResponse.model_validate(reminder)


@router.patch("/{application_id}/reminders/{reminder_id}/complete", response_model=dict)
def complete_application_reminder(
    application_id: int,
    reminder_id: int,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    """Mark a reminder action complete."""
    app = TrackingService.get_user_application(db, application_id, current_user.id)
    reminder = (
        db.query(ApplicationReminder)
        .filter(
            ApplicationReminder.id == reminder_id,
            ApplicationReminder.application_id == app.id,
        )
        .first()
    )
    if not reminder:
        return {"status": "error", "message": "Reminder not found"}

    reminder.is_completed = True
    db.commit()
    return {"status": "success", "message": "Reminder marked as completed."}


@router.post("/{application_id}/assistant", response_model=AssistantQueryResponse)
def ask_ai_assistant(
    application_id: int,
    request: AssistantQueryRequest,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
):
    """Evidence-grounded AI tracking assistant query."""
    app = TrackingService.get_user_application(db, application_id, current_user.id)
    result = TrackingAssistantService.answer_query(app, request.query)
    return AssistantQueryResponse(**result)
