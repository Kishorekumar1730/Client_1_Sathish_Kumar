"""Unit tests for GovSchemes Application Tracking Service (Module 3 & Module 4)."""

from datetime import UTC, datetime, timedelta

import pytest
from fastapi import HTTPException

from app.db.models import Scheme, User
from app.schemas.tracking import (
    ReminderCreate,
    TrackedApplicationCreate,
    TrackedApplicationUpdate,
)
from app.services.tracking_service import TrackingService


@pytest.fixture
def test_user(db_session):
    user = User(
        email="citizen_test@example.com",
        hashed_password="fakehashedpassword",
        full_name="Ramesh Sharma",
        phone="9876543210",
        state="Maharashtra",
        district="Pune",
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def other_user(db_session):
    user = User(
        email="other_citizen@example.com",
        hashed_password="fakehashedpassword2",
        full_name="Priya Patel",
        phone="9876543211",
        state="Gujarat",
        district="Ahmedabad",
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def sample_scheme(db_session):
    scheme = Scheme(
        title="PM Surya Ghar Muft Bijli Yojana",
        type="scheme",
        description="Rooftop solar subsidy scheme for residential households.",
        department="Ministry of New and Renewable Energy",
        application_type="direct_apply",
        official_application_url="https://pmsuryaghar.gov.in",
        is_direct_apply=True,
        is_active=True,
    )
    db_session.add(scheme)
    db_session.commit()
    db_session.refresh(scheme)
    return scheme


def test_start_or_resume_tracking(db_session, test_user, sample_scheme):
    """Verify initial tracking creation and duplicate resume handling."""
    data = TrackedApplicationCreate(scheme_id=sample_scheme.id, user_notes="Initiating solar tracker")

    # 1. First creation
    app, is_resumed = TrackingService.start_or_resume_tracking(db_session, test_user, data)
    assert is_resumed is False
    assert app.status == "NOT_STARTED"
    assert app.verification_level == "PENDING_VERIFICATION"
    assert app.user_id == test_user.id
    assert app.scheme_id == sample_scheme.id

    # Check initial event logged
    events = app.timeline_events
    assert len(events) >= 1
    assert events[0].event_type == "TRACKING_CREATED"

    # 2. Second attempt must resume without creating duplicate
    app2, is_resumed2 = TrackingService.start_or_resume_tracking(db_session, test_user, data)
    assert is_resumed2 is True
    assert app2.id == app.id


def test_launch_external_portal_workflow(db_session, test_user, sample_scheme):
    """Verify portal launch advances status from NOT_STARTED to APPLICATION_IN_PROGRESS."""
    data = TrackedApplicationCreate(scheme_id=sample_scheme.id)
    app, _ = TrackingService.start_or_resume_tracking(db_session, test_user, data)
    assert app.status == "NOT_STARTED"

    launch_data = TrackingService.launch_external_portal(db_session, app.id, test_user)
    assert launch_data["application_id"] == app.id
    assert launch_data["target_portal_url"] == "https://pmsuryaghar.gov.in"
    assert "return_guidance" in launch_data
    assert "sovereign" in launch_data["tracking_limitations"].lower()

    # Verify status changed in DB
    db_session.refresh(app)
    assert app.status == "APPLICATION_IN_PROGRESS"


def test_status_transition_matrix_and_guards(db_session, test_user, sample_scheme):
    """Verify allowed and disallowed status transitions."""
    data = TrackedApplicationCreate(scheme_id=sample_scheme.id)
    app, _ = TrackingService.start_or_resume_tracking(db_session, test_user, data)

    # Valid transition: NOT_STARTED -> APPLICATION_IN_PROGRESS
    update1 = TrackedApplicationUpdate(status="APPLICATION_IN_PROGRESS")
    app = TrackingService.update_application_status(db_session, app.id, test_user, update1)
    assert app.status == "APPLICATION_IN_PROGRESS"
    assert app.verification_level == "USER_CONFIRMED"

    # Disallowed transition: cannot jump from APPLICATION_IN_PROGRESS directly to DISBURSED_OR_BENEFIT_RECEIVED
    update_invalid = TrackedApplicationUpdate(status="DISBURSED_OR_BENEFIT_RECEIVED")
    with pytest.raises(HTTPException) as exc:
        TrackingService.update_application_status(db_session, app.id, test_user, update_invalid)
    assert exc.value.status_code == 400
    assert "Disallowed status transition" in exc.value.detail

    # Valid transition: APPLICATION_IN_PROGRESS -> SUBMITTED
    sub_date = datetime.now(UTC)
    update2 = TrackedApplicationUpdate(
        status="SUBMITTED",
        external_reference_number="PMSURYA/2026/987654",
        user_reported_submission_date=sub_date,
    )
    app = TrackingService.update_application_status(db_session, app.id, test_user, update2)
    assert app.status == "SUBMITTED"
    assert app.external_reference_number == "PMSURYA/2026/987654"

    # Citizen cannot self-assign OFFICIAL_API_VERIFIED
    update_cheat = TrackedApplicationUpdate(verification_level="OFFICIAL_API_VERIFIED")
    with pytest.raises(HTTPException) as exc_v:
        TrackingService.update_application_status(db_session, app.id, test_user, update_cheat, is_admin=False)
    assert exc_v.value.status_code == 403


def test_idor_protection_prevents_unauthorized_access(db_session, test_user, other_user, sample_scheme):
    """Verify user cannot read or update another citizen's tracking record."""
    data = TrackedApplicationCreate(scheme_id=sample_scheme.id)
    app, _ = TrackingService.start_or_resume_tracking(db_session, test_user, data)

    # other_user attempts to access test_user's application -> 404 Not Found
    with pytest.raises(HTTPException) as exc:
        TrackingService.get_user_application(db_session, app.id, other_user.id)
    assert exc.value.status_code == 404


def test_reminders_and_summary_aggregation(db_session, test_user, sample_scheme):
    """Verify reminder scheduling and dynamic summary calculations."""
    data = TrackedApplicationCreate(scheme_id=sample_scheme.id)
    app, _ = TrackingService.start_or_resume_tracking(db_session, test_user, data)

    future_due = datetime.now(UTC) + timedelta(days=5)
    rem_data = ReminderCreate(
        action_type="DEADLINE",
        title="Submit electricity bill copy",
        due_date=future_due,
    )
    reminder = TrackingService.add_reminder(db_session, app.id, test_user, rem_data)
    assert reminder.title == "Submit electricity bill copy"
    assert reminder.is_completed is False

    # Summary checks
    summary = TrackingService.get_user_summary(db_session, test_user.id)
    assert summary["total_tracked"] == 1
    assert summary["not_started"] == 1
    assert summary["upcoming_deadlines_count"] == 1

