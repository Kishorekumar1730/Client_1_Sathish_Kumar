"""End-to-end integration and unit tests for 24/7 Autonomous Monitoring, Staging, and Promotion Pipeline in backend."""

import os
import sys
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.agent.scheduler import AgentSchedulerService
from app.agent.staged_service import StagedSchemeService
from app.db.models import (
    AgentRunHistory,
    Category,
    PersistentReviewItem,
    Scheme,
)
from app.schemas.agent import (
    CandidateScheme,
    FetchResult,
    FetchStatus,
    LifecycleStatusEnum,
    SchemeValidationReport,
    ValidationIssue,
    ValidationIssueSeverity,
    ValidationStatusEnum,
)


@pytest.fixture
def test_category(db_session):
    """Ensure at least one category exists for promotion mapping."""
    cat = db_session.query(Category).first()
    if not cat:
        cat = Category(
            name="General Welfare",
            description="General public welfare programs",
            is_active=True,
        )
        db_session.add(cat)
        db_session.commit()
        db_session.refresh(cat)
    return cat


@pytest.fixture
def mock_candidate():
    """Create a sample valid CandidateScheme."""
    return CandidateScheme(
        title="Pradhan Mantri Autonomous Solar Scheme 2026",
        description="Comprehensive rooftop solar financial assistance subsidy for domestic households.",
        department="Ministry of New and Renewable Energy",
        benefits=[
            "₹30,000 per kW up to 2 kW capacity",
            "₹18,000 per kW for additional 3rd kW",
        ],
        required_documents=[
            "Aadhaar Card",
            "Latest Electricity Bill",
            "Bank Passbook Copy",
        ],
        official_information_url="https://www.myscheme.gov.in/schemes/pmsolar",
        official_application_url="https://pmsuryaghar.gov.in/apply",
        source_url="https://www.myscheme.gov.in/schemes/pmsolar",
        lifecycle_status=LifecycleStatusEnum.ACTIVE,
    )


def test_scheduler_worker_start_stop():
    """Test autonomous 24/7 worker thread lifecycle (startup and graceful shutdown)."""
    scheduler = AgentSchedulerService()
    assert scheduler.is_worker_running is False

    # Start background worker daemon
    scheduler.start_background_worker(poll_interval_seconds=10)
    assert scheduler.is_worker_running is True

    # Stop background worker daemon cleanly
    scheduler.stop_background_worker()
    assert scheduler.is_worker_running is False


def test_stage_candidate_and_review_routing(db_session, mock_candidate):
    """Test candidate staging into isolated staged_schemes table with persistent review routing."""
    val_report = SchemeValidationReport(
        scheme_title=mock_candidate.title,
        validation_status=ValidationStatusEnum.REQUIRES_REVIEW,
        issues=[
            ValidationIssue(
                field="eligibility_rules",
                rule="ELIGIBILITY_EVIDENCE",
                message="Eligibility documentation requires manual confirmation.",
                severity=ValidationIssueSeverity.WARNING,
            )
        ],
    )

    staged = StagedSchemeService.stage_candidate(
        db=db_session,
        run_id="run-test-001",
        source_id="myscheme",
        candidate=mock_candidate,
        validation_report=val_report,
    )

    assert staged.id is not None
    assert staged.title == mock_candidate.title
    assert staged.ingestion_status == "PENDING_REVIEW"
    assert staged.validation_score == 0.8

    # Check review queue item created in PostgreSQL
    review_item = (
        db_session.query(PersistentReviewItem)
        .filter(PersistentReviewItem.run_id == "run-test-001")
        .first()
    )
    assert review_item is not None
    assert review_item.entity_title == mock_candidate.title
    assert review_item.status == "PENDING"


def test_duplicate_check_against_live_and_staged(db_session, mock_candidate, test_category):
    """Test duplicate detection against both live schemes and staged records."""
    # Check on empty DB should be unique
    is_dup, reason = StagedSchemeService.check_duplicate_against_database(
        db=db_session,
        title=mock_candidate.title,
        official_url=mock_candidate.official_application_url,
    )
    assert is_dup is False

    # Add a live scheme
    live = Scheme(
        title=mock_candidate.title,
        category_id=test_category.id,
        department=mock_candidate.department,
        description=mock_candidate.description,
        benefits=mock_candidate.benefits,
        required_documents=mock_candidate.required_documents,
        official_url=mock_candidate.official_information_url,
        official_application_url=mock_candidate.official_application_url,
        is_active=True,
    )
    db_session.add(live)
    db_session.commit()

    # Re-check duplicate: must detect exact duplicate against live scheme
    is_dup_live, reason_live = StagedSchemeService.check_duplicate_against_database(
        db=db_session,
        title=mock_candidate.title,
        official_url=mock_candidate.official_application_url,
    )
    assert is_dup_live is True
    assert "Exact match" in reason_live or "Matching official URL" in reason_live


def test_promote_staged_scheme_to_live_database(db_session, mock_candidate, test_category):
    """Test human-in-the-loop 1-click promotion from staged_schemes to live production schemes table."""
    val_report = SchemeValidationReport(
        scheme_title=mock_candidate.title,
        validation_status=ValidationStatusEnum.VALID,
        issues=[],
    )

    staged = StagedSchemeService.stage_candidate(
        db=db_session,
        run_id="run-promote-test",
        source_id="myscheme",
        candidate=mock_candidate,
        validation_report=val_report,
    )

    # Promotion execution
    live_scheme = StagedSchemeService.promote_to_live_scheme(
        db=db_session,
        staged_id=staged.id,
        admin_user=MagicMock(email="admin@govschemes.gov.in"),
    )

    assert live_scheme.id is not None
    assert live_scheme.title == mock_candidate.title
    assert live_scheme.is_active is True
    assert live_scheme.is_direct_apply is True  # because official_application_url is present

    # Verify staged record updated to PROMOTED
    db_session.refresh(staged)
    assert staged.ingestion_status == "PROMOTED"
    assert staged.promoted_to_scheme_id == live_scheme.id
    assert staged.reviewed_by == "admin@govschemes.gov.in"

    # Verify queryable from live schemes table
    fetched = db_session.query(Scheme).filter(Scheme.id == live_scheme.id).first()
    assert fetched is not None
    assert fetched.title == mock_candidate.title


def test_reject_staged_scheme(db_session, mock_candidate):
    """Test candidate rejection with recorded audit rationale."""
    staged = StagedSchemeService.stage_candidate(
        db=db_session,
        run_id="run-reject-test",
        source_id="myscheme",
        candidate=mock_candidate,
    )

    rejected = StagedSchemeService.reject_staged_scheme(
        db=db_session,
        staged_id=staged.id,
        reason="Official portal lacks authentic government notification",
        admin_user=MagicMock(email="reviewer@govschemes.gov.in"),
    )

    assert rejected.ingestion_status == "REJECTED"
    assert any("Official portal lacks" in i.get("message", "") for i in (rejected.validation_issues or []))
    assert rejected.reviewed_by == "reviewer@govschemes.gov.in"

    # Confirm no row in live schemes
    live_count = db_session.query(Scheme).filter(Scheme.title == mock_candidate.title).count()
    assert live_count == 0


def test_api_staged_and_scheduler_endpoints(client, db_session, mock_candidate):
    """Test FastAPI endpoints for staged schemes, promotions, and 24/7 worker controls."""
    # Stage a candidate directly
    staged = StagedSchemeService.stage_candidate(
        db=db_session,
        run_id="run-api-test",
        source_id="myscheme",
        candidate=mock_candidate,
    )

    # 1. GET /api/v1/agent/staged
    res = client.get("/api/v1/agent/staged")
    assert res.status_code == 200
    items = res.json()
    assert any(it["id"] == staged.id for it in items)

    # 2. GET /api/v1/agent/staged/{id}
    res_detail = client.get(f"/api/v1/agent/staged/{staged.id}")
    assert res_detail.status_code == 200
    assert res_detail.json()["title"] == mock_candidate.title

    # 3. GET /api/v1/agent/scheduler/status
    res_status = client.get("/api/v1/agent/scheduler/status")
    assert res_status.status_code == 200
    status_data = res_status.json()
    assert "scheduler_active" in status_data
    assert "autonomous_worker_active" in status_data

    # 4. POST /api/v1/agent/scheduler/worker/start
    res_start = client.post("/api/v1/agent/scheduler/worker/start?poll_interval_seconds=30")
    assert res_start.status_code == 200
    assert res_start.json()["autonomous_worker_active"] is True

    # 5. POST /api/v1/agent/scheduler/worker/stop
    res_stop = client.post("/api/v1/agent/scheduler/worker/stop")
    assert res_stop.status_code == 200
    assert res_stop.json()["autonomous_worker_active"] is False

    # 6. POST /api/v1/agent/staged/{id}/reject
    res_reject = client.post(f"/api/v1/agent/staged/{staged.id}/reject?reason=Test+Rejection")
    assert res_reject.status_code == 200
    assert res_reject.json()["ingestion_status"] == "REJECTED"


def test_pipeline_crawl_execution_mocked(db_session):
    """Test full pipeline crawl execution with mock provider, staging candidates into DB."""
    scheduler = AgentSchedulerService()

    fake_html = """
    <html>
        <head><title>Central Ministry Welfare Schemes</title></head>
        <body>
            <h1>Central Drone Subsidy for Small Farmers</h1>
            <p>Provides up to 50% financial assistance for agricultural drone equipment.</p>
            <a href="https://agricoop.gov.in/apply">Apply Now</a>
        </body>
    </html>
    """

    mock_fetch = FetchResult(
        url="https://www.myscheme.gov.in",
        status=FetchStatus.SUCCESS,
        status_code=200,
        content=fake_html,
        content_type="text/html",
    )

    with patch("app.agent.scheduler.default_fetcher.fetch_page", return_value=mock_fetch):
        with patch("app.agent.scheduler.SessionLocal", return_value=db_session):
            outcome = scheduler.execute_pipeline_crawl(
                source_id="myscheme",
                trigger_type="TEST_CRAWL",
                force_mock_llm=True,
            )

            assert outcome["status"] == "completed"
            assert outcome["schemes_extracted"] >= 1
            assert outcome["schemes_staged"] >= 1

            # Verify AgentRunHistory was recorded
            run_hist = db_session.query(AgentRunHistory).filter(AgentRunHistory.run_id == outcome["run_id"]).first()
            assert run_hist is not None
            assert run_hist.status == "SUCCESS"
            assert run_hist.schemes_staged >= 1
