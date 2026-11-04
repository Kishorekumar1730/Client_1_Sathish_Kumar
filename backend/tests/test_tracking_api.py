"""Integration tests for Government Scheme & Loan Application Tracking APIs (Module 9 & Module 12)."""

from datetime import UTC, datetime, timedelta

from app.db.models import Scheme


def create_test_scheme(db_session, title="PMAY Urban Housing"):
    scheme = Scheme(
        title=title,
        type="scheme",
        description="Affordable housing interest subsidy scheme.",
        department="Ministry of Housing and Urban Affairs",
        application_type="direct_apply",
        official_application_url="https://pmaymis.gov.in",
        is_direct_apply=True,
        is_active=True,
    )
    db_session.add(scheme)
    db_session.commit()
    db_session.refresh(scheme)
    return scheme


def test_citizen_registration_and_login(client, db_session):
    """Test citizen registration, token generation, and profile fetching."""
    # Register
    reg_res = client.post(
        "/api/v1/auth/register",
        json={
            "email": "sunita.devi@example.com",
            "password": "SecurePassword123",
            "full_name": "Sunita Devi",
            "phone": "9812345678",
            "state": "Uttar Pradesh",
            "district": "Lucknow",
        },
    )
    assert reg_res.status_code == 201
    data = reg_res.json()
    assert data["status"] == "success"
    assert "access_token" in data
    token = data["access_token"]

    # Profile
    prof_res = client.get(
        "/api/v1/auth/profile",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert prof_res.status_code == 200
    assert prof_res.json()["email"] == "sunita.devi@example.com"
    assert prof_res.json()["full_name"] == "Sunita Devi"


def test_full_application_tracking_api_flow(client, db_session):
    """Scenario A & B: Start tracking, portal launch, report submission, and reminders."""
    # 1. Register Citizen A
    reg_res = client.post(
        "/api/v1/auth/register",
        json={
            "email": "vijay.kumar@example.com",
            "password": "Password123!",
            "full_name": "Vijay Kumar",
            "phone": "9898989898",
        },
    )
    token = reg_res.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    scheme = create_test_scheme(db_session, "Kisan Credit Card Subsidy")

    # 2. Start Tracking
    create_res = client.post(
        "/api/v1/tracking/",
        headers=auth_headers,
        json={"scheme_id": scheme.id, "user_notes": "Starting KCC application"},
    )
    assert create_res.status_code == 201
    app_data = create_res.json()["application"]
    app_id = app_data["id"]
    assert app_data["status"] == "NOT_STARTED"
    assert app_data["scheme_title"] == "Kisan Credit Card Subsidy"

    # 3. Launch Official Portal
    launch_res = client.post(
        f"/api/v1/tracking/{app_id}/portal-launch",
        headers=auth_headers,
    )
    assert launch_res.status_code == 200
    assert launch_res.json()["target_portal_url"] == "https://pmaymis.gov.in"

    # Verify status progressed to APPLICATION_IN_PROGRESS
    detail_res = client.get(f"/api/v1/tracking/{app_id}", headers=auth_headers)
    assert detail_res.status_code == 200
    assert detail_res.json()["status"] == "APPLICATION_IN_PROGRESS"

    # 4. User reports submission with reference number
    sub_date = datetime.now(UTC).isoformat()
    patch_res = client.patch(
        f"/api/v1/tracking/{app_id}",
        headers=auth_headers,
        json={
            "status": "SUBMITTED",
            "external_reference_number": "KCC-UP-2026-4455",
            "user_reported_submission_date": sub_date,
            "reason_or_notes": "Submitted application slip at canara bank branch",
        },
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["status"] == "SUBMITTED"
    assert patch_res.json()["external_reference_number"] == "KCC-UP-2026-4455"
    assert patch_res.json()["verification_level"] == "USER_CONFIRMED"

    # 5. Add reminder
    due_date = (datetime.now(UTC) + timedelta(days=10)).isoformat()
    rem_res = client.post(
        f"/api/v1/tracking/{app_id}/reminders",
        headers=auth_headers,
        json={
            "action_type": "FOLLOW_UP",
            "title": "Visit branch for land record verification",
            "due_date": due_date,
        },
    )
    assert rem_res.status_code == 201
    rem_id = rem_res.json()["id"]

    # 6. Mark reminder complete
    comp_res = client.patch(
        f"/api/v1/tracking/{app_id}/reminders/{rem_id}/complete",
        headers=auth_headers,
    )
    assert comp_res.status_code == 200
    assert comp_res.json()["status"] == "success"

    # 7. Check timeline events
    timeline_res = client.get(
        f"/api/v1/tracking/{app_id}/timeline",
        headers=auth_headers,
    )
    assert timeline_res.status_code == 200
    events = timeline_res.json()
    event_types = [e["event_type"] for e in events]
    assert "TRACKING_CREATED" in event_types
    assert "PORTAL_LAUNCHED" in event_types
    assert "STATUS_CHANGED" in event_types


def test_cross_user_idor_isolation(client, db_session):
    """Scenario E: Unauthorized access between citizens is prevented."""
    # User 1
    u1_res = client.post(
        "/api/v1/auth/register",
        json={"email": "u1@example.com", "password": "Password1!", "full_name": "User One"},
    )
    u1_token = u1_res.json()["access_token"]

    # User 2
    u2_res = client.post(
        "/api/v1/auth/register",
        json={"email": "u2@example.com", "password": "Password2!", "full_name": "User Two"},
    )
    u2_token = u2_res.json()["access_token"]

    scheme = create_test_scheme(db_session, "National Fellowship Scheme")

    # User 1 creates application
    app_res = client.post(
        "/api/v1/tracking/",
        headers={"Authorization": f"Bearer {u1_token}"},
        json={"scheme_id": scheme.id},
    )
    app_id = app_res.json()["application"]["id"]

    # User 2 tries to GET User 1's application -> 404
    idor_get = client.get(
        f"/api/v1/tracking/{app_id}",
        headers={"Authorization": f"Bearer {u2_token}"},
    )
    assert idor_get.status_code == 404

    # User 2 tries to PATCH User 1's application -> 404
    idor_patch = client.patch(
        f"/api/v1/tracking/{app_id}",
        headers={"Authorization": f"Bearer {u2_token}"},
        json={"status": "WITHDRAWN_OR_CLOSED"},
    )
    assert idor_patch.status_code == 404

