from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.models import Scheme
from app.schemas.user_profile import UserProfileBase


class RecommendationResult(BaseModel):
    scheme: Any  # Scheme DB model
    score: int
    match_reasons: list[str]
    status: str

    # Three-Tier Explainable Classification
    eligibility_classification: str = "Eligible Based on Available Rules"
    classification_code: str = "ELIGIBLE"  # ELIGIBLE, POTENTIALLY_ELIGIBLE, NOT_ELIGIBLE
    criteria_satisfied: list[str] = Field(default_factory=list)
    criteria_unmet: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
    ai_explanation: str | None = None
    important_restrictions: list[str] = Field(default_factory=list)

    class Config:
        arbitrary_types_allowed = True

class BaseRecommendationEngine(ABC):
    """
    Abstract interface for recommendation engines.
    Allows hot-swapping the deterministic engine with optional AI/ML enhancements.
    """
    @abstractmethod
    def get_recommendations(self, db: Session, user: UserProfileBase) -> list[RecommendationResult]:
        pass

class DeterministicRecommendationEngine(BaseRecommendationEngine):
    """
    Evidence-Backed Deterministic Eligibility Evaluation & Scoring Engine.
    Evaluates applicant profile against explicit verified database rules and classifies outcomes into:
    1. Eligible Based on Available Rules (ELIGIBLE)
    2. Potentially Eligible — More Information Required (POTENTIALLY_ELIGIBLE)
    3. Not Eligible Based on Known Criteria (NOT_ELIGIBLE)
    """

    def _evaluate_scheme(self, scheme: Scheme, user: UserProfileBase) -> RecommendationResult:
        score = 0
        criteria_satisfied: list[str] = []
        criteria_unmet: list[str] = []
        missing_information: list[str] = []
        important_restrictions: list[str] = []
        rules: dict[str, Any] = scheme.eligibility_rules or {}

        # Normalize user categories for case-insensitive matching
        user_categories = [c.strip().lower() for c in (user.categories or [])]
        user_goals = [g.strip().lower() for g in (user.assistance_goals or [])]

        # ----------------------------------------------------
        # 1. Geographic / Location Constraint
        # ----------------------------------------------------
        if scheme.state_applicability:
            sa = scheme.state_applicability.strip().lower()
            if sa in ("all", "central", "all india", "national"):
                criteria_satisfied.append("Central scheme applicable nationwide")
                score += 5
            else:
                user_state = (user.state or "").strip().lower()
                if user_state:
                    if sa == user_state or user_state in sa:
                        criteria_satisfied.append(f"Applicable for {user.state} residents")
                        score += 15
                    else:
                        criteria_unmet.append(f"Restricted to residents of {scheme.state_applicability} (Applicant state: {user.state})")
                else:
                    missing_information.append(f"State residency required (Scheme is specific to {scheme.state_applicability})")
        else:
            criteria_satisfied.append("Applicable across all states")
            score += 5

        # ----------------------------------------------------
        # 2. Hard Requirement: Age Constraints
        # ----------------------------------------------------
        min_age = rules.get("min_age")
        max_age = rules.get("max_age")
        user_age = user.age if user.age is not None else None

        if user_age is not None:
            if min_age is not None and user_age < min_age:
                criteria_unmet.append(f"Age {user_age} is below minimum requirement of {min_age} years")
            elif max_age is not None and user_age > max_age:
                criteria_unmet.append(f"Age {user_age} exceeds maximum age limit of {max_age} years")
            elif min_age is not None or max_age is not None:
                criteria_satisfied.append(f"Age {user_age} meets requirement ({min_age or 0}–{max_age or 'no max'} yrs)")
                score += 10
        else:
            if min_age is not None or max_age is not None:
                missing_information.append("Age required to verify age bracket compliance")

        # ----------------------------------------------------
        # 3. Hard Requirement: Income Constraints
        # ----------------------------------------------------
        max_income = rules.get("max_income")
        user_income = user.annual_income

        if max_income is not None:
            if user_income is not None:
                if user_income <= max_income:
                    criteria_satisfied.append(f"Annual income (₹{int(user_income):,}) within ceiling of ₹{int(max_income):,}")
                    score += 10
                else:
                    criteria_unmet.append(f"Annual income (₹{int(user_income):,}) exceeds maximum threshold of ₹{int(max_income):,}")
            else:
                missing_information.append(f"Income information required to verify financial limit of ₹{int(max_income):,}")

        # ----------------------------------------------------
        # 4. Gender Constraints (Hard or Soft)
        # ----------------------------------------------------
        genders = rules.get("genders") or ([rules.get("target_gender")] if rules.get("target_gender") else None)
        if genders:
            target_genders = [g.strip().lower() for g in genders]
            user_gender = (user.gender or "").strip().lower()

            if user_gender:
                matched_gender = user_gender in target_genders
                if rules.get("is_gender_mandatory", False):
                    if matched_gender:
                        criteria_satisfied.append(f"Exclusively designed for {user.gender} applicants")
                        score += 20
                    else:
                        criteria_unmet.append(f"Designated exclusively for {', '.join(genders)} applicants")
                else:
                    if matched_gender:
                        criteria_satisfied.append(f"Priority focus for {user.gender} applicants")
                        score += 15
            else:
                if rules.get("is_gender_mandatory", False):
                    missing_information.append(f"Gender required (Mandatory for {', '.join(genders)} applicants)")

        # ----------------------------------------------------
        # 5. Persona / Category & Occupation Matching
        # ----------------------------------------------------
        scheme_cat = (scheme.category or "").strip().lower()
        occupations = rules.get("occupations") or ([rules.get("target_occupation")] if rules.get("target_occupation") else None)
        target_occs = [o.strip().lower() for o in (occupations or [])]

        is_student_persona = "student" in user_categories or any("student" in c for c in user_categories) or (user.occupation and "student" in user.occupation.lower())
        is_farmer_persona = any(c in user_categories for c in ("farmer", "dairy farmer or livestock owner", "agriculture")) or (user.occupation and any(o in user.occupation.lower() for o in ("farm", "agri", "dairy")))
        is_business_persona = any(c in user_categories for c in ("entrepreneur or business owner", "self-employed individual", "artisan")) or (user.occupation and any(o in user.occupation.lower() for o in ("business", "self", "shop", "vendor", "artisan")))
        is_pwd_persona = "person with a disability" in user_categories or bool(user.disability_details and user.disability_details.get("is_applicable"))
        is_woman_persona = "woman seeking assistance" in user_categories or (user.gender and user.gender.lower() == "female")

        # A. Student Schemes
        if scheme_cat in ("students", "education") or any("student" in o for o in target_occs) or rules.get("target_category") == "Student":
            if is_student_persona:
                criteria_satisfied.append("Applicant is a student or enrolled in education")
                score += 25
                if user.education_level:
                    criteria_satisfied.append(f"Education level specified: {user.education_level}")
                    score += 5
                else:
                    missing_information.append("Current education level (school, undergraduate, postgraduate)")
            else:
                if rules.get("is_occupation_mandatory", False):
                    criteria_unmet.append("Scheme is reserved exclusively for students")
                else:
                    important_restrictions.append("Primary beneficiaries are students enrolled in recognized institutions")

        # B. Agricultural / Dairy Schemes
        if scheme_cat in ("dairy & agri", "agriculture", "farming") or any(o in target_occs for o in ("farmer", "dairy farmer", "agricultural laborer")) or rules.get("target_category") == "Farmer":
            if is_farmer_persona:
                criteria_satisfied.append("Applicant engages in farming, dairy, or agricultural activity")
                score += 25
                farmer_dict = user.farmer_details or {}
                landholding = farmer_dict.get("landholding_category") or farmer_dict.get("landholdingCategory")
                if landholding:
                    criteria_satisfied.append(f"Landholding category: {landholding}")
                    score += 5
                else:
                    missing_information.append("Landholding category (Marginal/Small/Large or landless cultivator)")
            else:
                if rules.get("is_occupation_mandatory", False):
                    criteria_unmet.append("Scheme requires engaged participation in agriculture or animal husbandry")
                else:
                    important_restrictions.append("Targeted at farmers, dairy owners, and agricultural laborers")

        # C. Business / MSME Schemes
        if scheme_cat in ("business", "msme", "entrepreneurship") or any(o in target_occs for o in ("business", "self employed", "entrepreneur", "artisan")) or rules.get("target_category") in ("Entrepreneur / MSME", "Business", "Woman Seeking Assistance"):
            if is_business_persona or is_woman_persona:
                criteria_satisfied.append("Applicant operates or proposes an enterprise, micro-business, or trade")
                score += 25
                biz_dict = user.business_details or {}
                sector = biz_dict.get("sector")
                if sector:
                    criteria_satisfied.append(f"Business sector: {sector}")
                    score += 5
            else:
                if rules.get("is_occupation_mandatory", False):
                    criteria_unmet.append("Scheme is reserved for active or aspiring entrepreneurs and business owners")
                else:
                    important_restrictions.append("Designed to support business enterprises and self-employed artisans")

        # D. Disability-focused Schemes
        if "differently abled" in scheme.title.lower() or "disability" in scheme.title.lower() or rules.get("target_category") == "Person with a Disability" or rules.get("min_disability_percentage"):
            if is_pwd_persona:
                criteria_satisfied.append("Dedicated assistance provision for persons with disabilities")
                score += 30
                dis_dict = user.disability_details or {}
                pct = dis_dict.get("certified_percentage") or dis_dict.get("certifiedPercentage")
                if pct:
                    criteria_satisfied.append(f"Disability benchmark documented ({pct}%)")
                else:
                    missing_information.append("Government benchmark disability certification (40%+)")
            else:
                criteria_unmet.append("Scheme specifically designated for persons with certified disabilities")

        # E. Housing Schemes
        if scheme_cat == "housing" or rules.get("target_category") == "Housing Seeker":
            if "housing assistance seeker" in user_categories or "housing seeker" in user_categories or any("housing" in g for g in user_goals):
                criteria_satisfied.append("Applicant has stated an objective for housing support")
                score += 20
            if rules.get("must_not_own_pucca_house") or rules.get("requires_no_pucca_house"):
                house_dict = user.housing_details or {}
                owns_house = house_dict.get("owns_pucca_house") if "owns_pucca_house" in house_dict else house_dict.get("ownsPuccaHouse")
                if owns_house is True:
                    criteria_unmet.append("Mandatory rule: Beneficiary must not own a permanent pucca house")
                elif owns_house is False:
                    criteria_satisfied.append("Confirmed: Does not own an existing permanent pucca house")
                    score += 10
                else:
                    missing_information.append("Confirmation that family does not own a permanent pucca house")

        # ----------------------------------------------------
        # 6. Social Category Matching
        # ----------------------------------------------------
        social_cats = rules.get("social_categories") or ([rules.get("target_social_category")] if rules.get("target_social_category") else None)
        if social_cats:
            target_cats = [c.strip().lower() for c in social_cats]
            user_sc = (user.social_category or "").strip().lower()

            if user_sc:
                matched_sc = user_sc in target_cats
                if rules.get("is_social_category_mandatory", False):
                    if matched_sc:
                        criteria_satisfied.append(f"Designated for {user.social_category} category")
                        score += 20
                    else:
                        criteria_unmet.append(f"Designated exclusively for {', '.join(social_cats)} community applicants")
                else:
                    if matched_sc:
                        criteria_satisfied.append(f"Targeted assistance for {user.social_category} applicants")
                        score += 15
            else:
                if rules.get("is_social_category_mandatory", False):
                    missing_information.append(f"Social category verification required (Restricted to {', '.join(social_cats)})")

        # ----------------------------------------------------
        # 7. Financial Preferences & Loan Amount
        # ----------------------------------------------------
        max_loan = scheme.max_loan_amount
        if scheme.type == "loan":
            if any(g in user_goals for g in ("personal loan", "business or msme loan", "education loan", "agricultural loan", "government loan")):
                criteria_satisfied.append("Matches stated goal for credit / loan assistance")
                score += 15

            if max_loan and user.loan_amount:
                if user.loan_amount <= max_loan:
                    criteria_satisfied.append(f"Requested loan (₹{int(user.loan_amount):,}) within limit of ₹{int(max_loan):,}")
                    score += 15
                else:
                    important_restrictions.append(f"Requested loan exceeds maximum scheme loan limit of ₹{int(max_loan):,}")
        else:
            if any(g in user_goals for g in ("scholarship", "grant or financial assistance", "subsidy", "pension or social welfare")):
                criteria_satisfied.append("Matches interest in subsidies, scholarships, or grants")
                score += 15

        # ----------------------------------------------------
        # 8. Determine Three-Tier Classification
        # ----------------------------------------------------
        if len(criteria_unmet) > 0:
            classification = "Not Eligible Based on Known Criteria"
            code = "NOT_ELIGIBLE"
            status = "Not Eligible"
        elif len(missing_information) > 0:
            classification = "Potentially Eligible — More Information Required"
            code = "POTENTIALLY_ELIGIBLE"
            status = "Potentially Eligible"
            score = max(score, 15)
        else:
            classification = "Eligible Based on Available Rules"
            code = "ELIGIBLE"
            status = "Recommended"
            score = max(score, 20)

        # Baseline explainable reasons for cards
        match_reasons = criteria_satisfied[:4] if criteria_satisfied else ["Meets baseline criteria"]

        return RecommendationResult(
            scheme=scheme,
            score=score,
            match_reasons=match_reasons,
            status=status,
            eligibility_classification=classification,
            classification_code=code,
            criteria_satisfied=criteria_satisfied,
            criteria_unmet=criteria_unmet,
            missing_information=missing_information,
            important_restrictions=important_restrictions
        )

    def get_recommendations(
        self,
        db: Session,
        user: UserProfileBase,
        include_not_eligible: bool = False
    ) -> list[RecommendationResult]:
        from sqlalchemy.orm import joinedload
        all_schemes = db.query(Scheme).options(joinedload(Scheme.category_ref)).filter(Scheme.is_active).all()

        results: list[RecommendationResult] = []
        for scheme in all_schemes:
            evaluated = self._evaluate_scheme(scheme, user)
            if evaluated.classification_code != "NOT_ELIGIBLE" or include_not_eligible:
                results.append(evaluated)

        # Sort Order:
        # Tier 1 (ELIGIBLE) first (by score desc)
        # Tier 2 (POTENTIALLY_ELIGIBLE) second (by score desc)
        # Tier 3 (NOT_ELIGIBLE) last (by score desc)
        tier_weight = {
            "ELIGIBLE": 2000,
            "POTENTIALLY_ELIGIBLE": 1000,
            "NOT_ELIGIBLE": 0
        }

        results.sort(key=lambda r: (tier_weight.get(r.classification_code, 0) + r.score), reverse=True)
        return results

# Dependency Injection for the engine
def get_engine() -> BaseRecommendationEngine:
    return DeterministicRecommendationEngine()
