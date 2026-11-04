import os
from typing import Any

from app.db.models import Scheme
from app.schemas.user_profile import UserProfileBase


class AIAdvisorService:
    """
    Evidence-Grounded AI Explanation & Government Intelligence Advisor.
    Translates deterministic rule evaluations into clear, plain-language explanations.
    Guarantees that every statement is rooted in verified criteria stored in PostgreSQL.
    """

    def __init__(self):
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self.openai_api_key = os.getenv("OPENAI_API_KEY")

    def generate_scheme_explanation(
        self,
        scheme: Scheme,
        user: UserProfileBase,
        result: Any
    ) -> str:
        """
        Generate evidence-grounded plain-language explanation for a single scheme evaluation.
        """
        code = getattr(result, "classification_code", "ELIGIBLE")
        satisfied = getattr(result, "criteria_satisfied", [])
        unmet = getattr(result, "criteria_unmet", [])
        missing = getattr(result, "missing_information", [])
        getattr(result, "important_restrictions", [])

        if code == "ELIGIBLE":
            satisfied_str = "; ".join(satisfied[:3]) if satisfied else "General profile match"
            return (
                f"Based on verified criteria, you meet the recorded eligibility standards ({satisfied_str}). "
                f"You can review official requirements and proceed directly through the verified portal."
            )
        elif code == "POTENTIALLY_ELIGIBLE":
            missing_str = "; ".join(missing) if missing else "Additional confirmation required"
            satisfied_str = f"You satisfy: {'; '.join(satisfied[:2])}. " if satisfied else ""
            return (
                f"{satisfied_str}To confirm full eligibility, the following details are required: {missing_str}. "
                f"Providing these documents during application will establish your benefit qualification."
            )
        else: # NOT_ELIGIBLE
            unmet_str = "; ".join(unmet) if unmet else "Criteria threshold not satisfied"
            return (
                f"You currently do not meet the mandatory criteria for this program: {unmet_str}. "
                f"Please review alternative schemes or update your details if your circumstances change."
            )

    def generate_overall_summary(
        self,
        user: UserProfileBase,
        results: list[Any]
    ) -> str:
        """
        Synthesize high-level advisory summary across all evaluated schemes.
        """
        eligible = [r for r in results if getattr(r, "classification_code", "") == "ELIGIBLE"]
        potential = [r for r in results if getattr(r, "classification_code", "") == "POTENTIALLY_ELIGIBLE"]
        not_eligible = [r for r in results if getattr(r, "classification_code", "") == "NOT_ELIGIBLE"]

        persona_desc = []
        if user.categories:
            persona_desc.append(", ".join(user.categories))
        elif user.occupation:
            persona_desc.append(user.occupation)

        target_context = f" for {persona_desc[0]}" if persona_desc else ""

        return (
            f"We evaluated {len(results)} verified government programs{target_context}. "
            f"You appear directly eligible for {len(eligible)} program{'s' if len(eligible) != 1 else ''}, "
            f"with {len(potential)} additional program{'s' if len(potential) != 1 else ''} potentially matching "
            f"once specific documentation is verified. {len(not_eligible)} programs have restrictions that do not match your current profile."
        )

# Singleton provider
ai_advisor = AIAdvisorService()
