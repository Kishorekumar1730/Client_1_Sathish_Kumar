"""Persistent Staging and Promotion Service for GovSchemes AI Agent.

Safely bridges scraped candidate schemes from staging into the production PostgreSQL schemes table
via explicit human-in-the-loop admin approval or verified confidence threshold promotion.
"""

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.db.models import (
    AdminUser,
    Category,
    PersistentReviewItem,
    Scheme,
    StagedScheme,
)
from app.schemas.agent import CandidateScheme

logger = get_logger(__name__)


class StagedSchemeService:
    """Manages persistent staging, duplicate checking, and promotion of discovered schemes."""

    @staticmethod
    def _find_category_id(db: Session, department: str | None, title: str | None) -> tuple[int | None, str | None]:
        """Match appropriate category from PostgreSQL categories table."""
        categories = db.query(Category).filter(Category.is_active.is_(True)).all()
        text_corpus = f"{department or ''} {title or ''}".lower()

        # Keyword heuristics matching existing 5 categories: Education, Agriculture, Business, Housing, Health
        keyword_map = {
            "scholarship": "Education",
            "student": "Education",
            "school": "Education",
            "college": "Education",
            "kisan": "Agriculture",
            "farmer": "Agriculture",
            "agriculture": "Agriculture",
            "crop": "Agriculture",
            "business": "Business",
            "entrepreneur": "Business",
            "loan": "Business",
            "credit": "Business",
            "mudra": "Business",
            "awas": "Housing",
            "housing": "Housing",
            "urban": "Housing",
            "health": "Health",
            "medical": "Health",
            "ayushman": "Health",
        }

        for kw, cat_name in keyword_map.items():
            if kw in text_corpus:
                for cat in categories:
                    if cat.name.lower() == cat_name.lower():
                        return cat.id, cat.name

        # Default fallback
        if categories:
            return categories[0].id, categories[0].name
        return None, None

    @staticmethod
    def check_duplicate_against_database(
        db: Session, title: str, official_url: str | None
    ) -> tuple[bool, str | None]:
        """Check whether candidate matches an existing scheme in PostgreSQL."""
        # 1. Exact title match (case-insensitive)
        existing = db.query(Scheme).filter(func.lower(Scheme.title) == title.strip().lower()).first()
        if existing:
            return True, f"Exact match with existing Scheme #{existing.id}: '{existing.title}'"

        # 2. Exact official application URL match
        if official_url:
            clean_url = official_url.strip()
            existing_url = db.query(Scheme).filter(
                (Scheme.official_application_url == clean_url)
                | (Scheme.official_url == clean_url)
            ).first()
            if existing_url:
                return True, f"Matching official URL with Scheme #{existing_url.id}: '{existing_url.title}'"

        return False, None

    @staticmethod
    def stage_candidate(
        db: Session,
        run_id: str,
        source_id: str,
        candidate: CandidateScheme,
        validation_report: Any = None,
        link_verification: Any = None,
    ) -> StagedScheme:
        """Persist candidate into staged_schemes table in PostgreSQL."""
        # Check database duplicates
        is_dup, dup_reason = StagedSchemeService.check_duplicate_against_database(
            db, candidate.title, candidate.official_application_url or candidate.official_information_url
        )

        cat_id, cat_name = StagedSchemeService._find_category_id(db, candidate.department, candidate.title)

        issues = []
        if validation_report and hasattr(validation_report, "issues"):
            issues = [i.model_dump() if hasattr(i, "model_dump") else str(i) for i in validation_report.issues]
        if is_dup:
            issues.append({"severity": "WARNING", "rule": "DUPLICATE_CHECK", "message": dup_reason})

        link_status = "unverified"
        if link_verification:
            if hasattr(link_verification, "link_status"):
                link_status = (
                    link_verification.link_status.value
                    if hasattr(link_verification.link_status, "value")
                    else str(link_verification.link_status)
                )
            elif hasattr(link_verification, "is_accessible"):
                link_status = "verified" if link_verification.is_accessible else "broken"

        val_status = "valid"
        score = 1.0
        if validation_report and hasattr(validation_report, "validation_status"):
            val_status = (
                validation_report.validation_status.value
                if hasattr(validation_report.validation_status, "value")
                else str(validation_report.validation_status)
            )
        if validation_report and hasattr(validation_report, "score"):
            score = validation_report.score
        elif is_dup:
            score = 0.5
        elif issues:
            score = 0.8

        staged = StagedScheme(
            run_id=run_id,
            source_id=source_id,
            source_url=candidate.source_url or "https://www.myscheme.gov.in",
            title=candidate.title.strip()[:255],
            description=candidate.description.strip(),
            department=candidate.department[:255] if candidate.department else None,
            type="loan" if "loan" in (candidate.scheme_type or "").lower() or candidate.max_loan_amount else "scheme",
            category_id=cat_id,
            category_name=cat_name,
            state_applicability=candidate.state_applicability or "All India",
            district_applicability=candidate.district_applicability,
            benefits=candidate.benefits or [],
            required_documents=candidate.required_documents or [],
            eligibility_rules=candidate.eligibility_rules or {},
            max_loan_amount=candidate.max_loan_amount,
            official_application_url=candidate.official_application_url,
            official_information_url=candidate.official_information_url,
            validation_status=val_status,
            validation_score=score,
            validation_issues=issues,
            link_status=link_status,
            ingestion_status="PENDING_REVIEW",
        )
        db.add(staged)
        db.commit()
        db.refresh(staged)

        # If issues or duplicate detected, record in review_queue_items
        if issues or is_dup:
            review_item = PersistentReviewItem(
                item_id=f"rev-{staged.id}-{run_id[:8]}",
                run_id=run_id,
                entity_title=staged.title,
                entity_type=staged.type,
                priority="HIGH" if is_dup else "MEDIUM",
                status="PENDING",
                reason=dup_reason or (issues[0].get("message") if isinstance(issues[0], dict) else str(issues[0])),
                source_url=staged.source_url,
                staged_scheme_id=staged.id,
            )
            db.add(review_item)
            db.commit()

        logger.info("Staged candidate scheme '%s' (ID #%d) for run [%s]", staged.title, staged.id, run_id)
        return staged

    @staticmethod
    def get_staged_schemes(
        db: Session,
        status_filter: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[StagedScheme]:
        """Retrieve paginated staged schemes with optional status filtering."""
        query = db.query(StagedScheme)
        if status_filter:
            query = query.filter(StagedScheme.ingestion_status == status_filter.upper())
        return query.order_by(StagedScheme.created_at.desc()).offset(offset).limit(limit).all()

    @staticmethod
    def get_staged_scheme_by_id(db: Session, staged_id: int) -> StagedScheme | None:
        """Fetch single staged scheme record."""
        return db.query(StagedScheme).filter(StagedScheme.id == staged_id).first()

    @staticmethod
    def promote_to_live_scheme(
        db: Session, staged_id: int, admin_user: AdminUser | None = None
    ) -> Scheme:
        """Promote a verified staged candidate into the live PostgreSQL schemes table.

        Strictly enforces the 30-column production contract.
        """
        staged = StagedSchemeService.get_staged_scheme_by_id(db, staged_id)
        if not staged:
            raise ValueError(f"Staged scheme #{staged_id} does not exist.")

        if staged.ingestion_status == "PROMOTED" and staged.promoted_to_scheme_id:
            existing = db.query(Scheme).filter(Scheme.id == staged.promoted_to_scheme_id).first()
            if existing:
                return existing

        now_utc = datetime.now(UTC)
        app_url = staged.official_application_url
        info_url = staged.official_information_url or staged.source_url
        official_url = app_url or info_url or staged.source_url

        # Build production 30-column row strictly
        new_scheme = Scheme(
            title=staged.title[:255],
            description=staged.description,
            official_url=official_url[:500] if official_url else None,
            created_at=now_utc,
            department=staged.department[:255] if staged.department else None,
            is_direct_apply=bool(app_url and staged.validation_status == "valid"),
            type=staged.type or "scheme",
            category_id=staged.category_id,
            state_applicability=staged.state_applicability or "All India",
            district_applicability=staged.district_applicability,
            benefits=staged.benefits or [],
            required_documents=staged.required_documents or [],
            application_type="direct_apply" if app_url else "onsite_enquiry",
            max_loan_amount=staged.max_loan_amount,
            eligibility_rules=staged.eligibility_rules or {},
            is_active=True,
            updated_at=now_utc,
            source_name="GovSchemes AI Discovery Agent",
            source_url=staged.source_url[:500] if staged.source_url else None,
            last_verified_at=now_utc,
            official_information_url=info_url[:500] if info_url else None,
            official_application_url=app_url[:500] if app_url else None,
            link_status=staged.link_status or "verified",
            last_checked_at=now_utc,
            final_redirect_url=app_url or info_url,
            verification_notes=f"Promoted to live database from StagedScheme #{staged.id} by {admin_user.email if admin_user else 'Autonomous Scheduler'}.",
            aliases=[],
            jurisdiction="CENTRAL" if "all india" in (staged.state_applicability or "").lower() else "STATE",
            source_excerpt=staged.description[:200] if staged.description else None,
        )

        db.add(new_scheme)
        db.flush()  # Generates new_scheme.id

        # Update staged record state
        staged.ingestion_status = "PROMOTED"
        staged.promoted_to_scheme_id = new_scheme.id
        staged.reviewed_by = admin_user.email if admin_user else "Autonomous System"
        staged.reviewed_at = now_utc
        staged.updated_at = now_utc

        # Resolve associated review items
        for r_item in staged.review_items:
            r_item.status = "RESOLVED"
            r_item.resolved_by = admin_user.email if admin_user else "Autonomous System"
            r_item.resolution_notes = f"Promoted to live scheme #{new_scheme.id}."
            r_item.resolved_at = now_utc

        db.commit()
        db.refresh(new_scheme)
        logger.info("Successfully promoted StagedScheme #%d to live Scheme #%d: '%s'", staged.id, new_scheme.id, new_scheme.title)
        return new_scheme

    @staticmethod
    def reject_staged_scheme(
        db: Session, staged_id: int, reason: str, admin_user: AdminUser | None = None
    ) -> StagedScheme:
        """Reject a staged candidate scheme with rationale."""
        staged = StagedSchemeService.get_staged_scheme_by_id(db, staged_id)
        if not staged:
            raise ValueError(f"Staged scheme #{staged_id} does not exist.")

        now_utc = datetime.now(UTC)
        issues = list(staged.validation_issues or [])
        issues.append({"severity": "CRITICAL", "rule": "ADMIN_REJECTION", "message": reason})
        staged.validation_issues = issues
        staged.ingestion_status = "REJECTED"
        staged.reviewed_by = admin_user.email if admin_user else "Admin"
        staged.reviewed_at = now_utc
        staged.updated_at = now_utc

        for r_item in staged.review_items:
            r_item.status = "DISMISSED"
            r_item.resolved_by = admin_user.email if admin_user else "Admin"
            r_item.resolution_notes = f"Rejected: {reason}"
            r_item.resolved_at = now_utc

        db.commit()
        db.refresh(staged)
        logger.info("Rejected StagedScheme #%d. Reason: %s", staged.id, reason)
        return staged
