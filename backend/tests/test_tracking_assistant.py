"""Unit tests for AI Tracking Assistant (Module 5 & Module 7)."""

from app.db.models import Scheme, TrackedApplication, User
from app.services.tracking_assistant import TrackingAssistantService


def test_ai_assistant_grounded_response_for_status(db_session):
    """Scenario F: AI assistant answers status queries with factual grounding and advisory."""
    user = User(
        email="ai_citizen@example.com",
        hashed_password="pw",
        full_name="Anjali Rao",
    )
    db_session.add(user)
    db_session.commit()

    scheme = Scheme(
        title="Post Matric Scholarship for SC Students",
        type="scheme",
        description="State educational stipend.",
        department="Ministry of Social Justice and Empowerment",
        required_documents=["Caste Certificate", "Income Proof", "Marksheet"],
        official_application_url="https://scholarships.gov.in",
    )
    db_session.add(scheme)
    db_session.commit()

    app = TrackedApplication(
        user_id=user.id,
        scheme_id=scheme.id,
        status="SUBMITTED",
        verification_level="USER_CONFIRMED",
        external_reference_number="NSP-2026-9900",
    )
    db_session.add(app)
    db_session.commit()
    db_session.refresh(app)

    # 1. Ask about current status
    res = TrackingAssistantService.answer_query(app, "What is my current application status?")
    assert "SUBMITTED" in res["answer"]
    assert "USER_CONFIRMED" in res["answer"]
    assert "Official Scheme Record" in res["evidence_sources"][0]
    assert "Citizen Self-Report" in res["verification_advisory"]

    # 2. Ask about required documents
    res_docs = TrackingAssistantService.answer_query(app, "What documents do I need?")
    assert "Caste Certificate" in res_docs["answer"]
    assert "Income Proof" in res_docs["answer"]

    # 3. Evidence grounding check: does not invent fake facts or approvals
    assert "guarantee" not in res["answer"].lower()
    assert "approved" not in res["answer"].lower() or "marked as" in res["answer"].lower()

