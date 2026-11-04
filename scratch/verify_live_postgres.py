"""Verification script to test live PostgreSQL staging and promotion pipeline."""

import os
import sys

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.agent.staged_service import StagedSchemeService
from app.db.database import SessionLocal
from app.db.models import Scheme, StagedScheme
from app.schemas.agent import (
    CandidateScheme,
    LifecycleStatusEnum,
    SchemeValidationReport,
    ValidationStatusEnum,
)


def verify_live_pipeline():
    db = SessionLocal()
    try:
        initial_count = db.query(Scheme).count()
        print(f"Initial live scheme count: {initial_count}")

        cand = CandidateScheme(
            title="PM Live Staging Test Scheme 2026",
            description="Automated verification candidate to test live PostgreSQL promotion pipeline.",
            department="Ministry of Electronics and Information Technology",
            category="Business",
            benefits=["DBT subsidy up to Rs 50,000"],
            required_documents=["Aadhaar Card"],
            official_information_url="https://www.myscheme.gov.in/schemes/pmtest",
            official_application_url="https://services.india.gov.in/service/detail/test",
            source_url="https://www.myscheme.gov.in",
            lifecycle_status=LifecycleStatusEnum.ACTIVE,
        )

        val = SchemeValidationReport(
            scheme_title=cand.title,
            validation_status=ValidationStatusEnum.VALID,
            issues=[],
        )

        staged = StagedSchemeService.stage_candidate(
            db=db,
            run_id="live-test-run-001",
            source_id="myscheme",
            candidate=cand,
            validation_report=val,
        )
        print(f"1. Candidate Staged: ID #{staged.id}, Status: {staged.ingestion_status}")

        # Promote candidate to live database
        promoted = StagedSchemeService.promote_to_live_scheme(db, staged.id)
        print(f"2. Promoted to Live Schemes Table: Scheme ID #{promoted.id}, Title: '{promoted.title}'")

        # Verify in live table
        live = db.query(Scheme).filter(Scheme.id == promoted.id).first()
        assert live is not None
        assert live.is_active is True
        print(f"3. Live Scheme Query Verified: Direct Apply = {live.is_direct_apply}, Category = {live.category}")

        # Clean up test records to preserve pristine database
        db.delete(live)
        db.delete(staged)
        db.commit()

        final_count = db.query(Scheme).count()
        print(f"4. Cleanup verified. Scheme count restored to: {final_count}")
        assert final_count == initial_count
        print("ALL LIVE POSTGRESQL VERIFICATIONS PASSED SUCCESSFULLY!")

    finally:
        db.close()


if __name__ == "__main__":
    verify_live_pipeline()

