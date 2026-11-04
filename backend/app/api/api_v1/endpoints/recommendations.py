from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api import deps
from app.schemas.recommendation import RecommendationRequest, RecommendationResponse
from app.schemas.user_profile import UserProfileBase
from app.services.ai_advisor import ai_advisor
from app.services.recommendation import get_engine

router = APIRouter()

@router.post("/", response_model=RecommendationResponse)
@router.post("", response_model=RecommendationResponse, include_in_schema=False)
def compute_recommendations(profile: RecommendationRequest, db: Session = Depends(deps.get_db)):
    """
    Compute inclusive, adaptive, explainable recommended schemes based on user profile.
    """
    user_data = UserProfileBase(
        full_name=profile.full_name or "Applicant",
        age=profile.age if profile.age is not None else 25,
        gender=profile.gender,
        state=profile.state,
        district=profile.district,
        annual_income=profile.annual_income if profile.annual_income is not None else 0.0,
        social_category=profile.social_category,
        occupation=profile.occupation,
        loan_amount=profile.loan_amount,
        categories=profile.categories or [],
        residence_area=profile.residence_area,
        education_level=profile.education_level,
        course_type=profile.course_type,
        institution_type=profile.institution_type,
        farmer_details=profile.farmer_details or {},
        business_details=profile.business_details or {},
        disability_details=profile.disability_details or {},
        housing_details=profile.housing_details or {},
        assistance_goals=profile.assistance_goals or []
    )

    engine = get_engine()
    recommendation_results = engine.get_recommendations(db, user_data)

    results = []
    eligible_count = 0
    potentially_eligible_count = 0
    not_eligible_count = 0

    for res in recommendation_results:
        scheme = res.scheme
        score = res.score

        # Track counts by tier
        code = getattr(res, "classification_code", "ELIGIBLE")
        if code == "ELIGIBLE":
            eligible_count += 1
        elif code == "POTENTIALLY_ELIGIBLE":
            potentially_eligible_count += 1
        else:
            not_eligible_count += 1

        # Extract flat key_benefit
        key_benefit = "See official details."
        if scheme.benefits and isinstance(scheme.benefits, list) and len(scheme.benefits) > 0:
            key_benefit = scheme.benefits[0]

        # Generate evidence-grounded AI plain-language explanation
        ai_exp = ai_advisor.generate_scheme_explanation(scheme, user_data, res)

        scheme_dict = {
            "id": scheme.id,
            "title": scheme.title,
            "type": scheme.type,
            "department": scheme.department,
            "category_id": scheme.category_id,
            "category": scheme.category_ref.name if scheme.category_ref else "General",
            "state_applicability": scheme.state_applicability,
            "district_applicability": scheme.district_applicability,
            "description": scheme.description,
            "benefits": scheme.benefits,
            "key_benefit": key_benefit,
            "required_documents": scheme.required_documents,
            "application_type": scheme.application_type,
            "official_url": scheme.official_url,
            "is_direct_apply": scheme.is_direct_apply,
            "max_loan_amount": scheme.max_loan_amount,
            "eligibility_rules": scheme.eligibility_rules,
            "source_name": scheme.source_name,
            "source_url": scheme.source_url,
            "last_verified_at": scheme.last_verified_at.isoformat() if scheme.last_verified_at else None,
            "official_information_url": scheme.official_information_url,
            "official_application_url": scheme.official_application_url,
            "link_status": scheme.link_status,
            "last_checked_at": scheme.last_checked_at.isoformat() if scheme.last_checked_at else None,
            "final_redirect_url": scheme.final_redirect_url,
            "verification_notes": scheme.verification_notes,
            "aliases": getattr(scheme, "aliases", []) or [],
            "jurisdiction": getattr(scheme, "jurisdiction", "Central") or "Central",
            "source_excerpt": getattr(scheme, "source_excerpt", None),
            "is_active": scheme.is_active,
            "score": score,
            "match_reasons": res.match_reasons,
            "status": res.status,
            "eligibility_classification": res.eligibility_classification,
            "classification_code": res.classification_code,
            "criteria_satisfied": res.criteria_satisfied,
            "criteria_unmet": res.criteria_unmet,
            "missing_information": res.missing_information,
            "ai_explanation": ai_exp,
            "important_restrictions": res.important_restrictions
        }
        results.append(scheme_dict)

    ai_summary = ai_advisor.generate_overall_summary(user_data, recommendation_results)

    return {
        "results": results,
        "total_matches": len(results),
        "eligible_count": eligible_count,
        "potentially_eligible_count": potentially_eligible_count,
        "not_eligible_count": not_eligible_count,
        "assessed_categories": user_data.categories,
        "ai_summary": ai_summary
    }
