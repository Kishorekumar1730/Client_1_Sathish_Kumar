"""Mock LLM Provider for GovSchemes AI Agent testing and offline development.

Produces deterministic CandidateScheme objects grounded in the provided CleanedWebpage
evidence snippets without calling external paid APIs.
"""

import re
from typing import Any

from app.agent.cleaner import CleanedWebpage
from app.agent.llm.base import BaseLLMProvider
from app.schemas.agent import CandidateScheme, SchemeTypeEnum


class MockLLMProvider(BaseLLMProvider):
    """Deterministic mock extraction provider for automated testing and unconfigured environments."""

    def __init__(
        self,
        model_name: str = "synthetic-mock-v1",
        predefined_schemes: list[CandidateScheme] | None = None,
    ):
        self._model_name = model_name
        self.predefined_schemes = predefined_schemes

    @property
    def provider_name(self) -> str:
        return "mock"

    @property
    def model_name(self) -> str:
        return self._model_name

    def extract_schemes(
        self,
        cleaned_page: CleanedWebpage,
        context: dict[str, Any] | None = None,
    ) -> list[CandidateScheme]:
        """Extract candidate schemes from cleaned webpage using deterministic parsing."""
        if self.predefined_schemes is not None:
            return [s.model_copy() for s in self.predefined_schemes]

        text = cleaned_page.clean_markdown
        title = cleaned_page.page_title or "Government Scheme Portal"

        # Determine scheme type from text analysis
        text_lower = text.lower()
        scheme_type = SchemeTypeEnum.UNKNOWN
        max_loan_amount = None

        if "scholarship" in text_lower or "fellowship" in text_lower or "stipend" in text_lower:
            scheme_type = SchemeTypeEnum.SCHOLARSHIP
        elif "stand-up" in text_lower or "loan" in text_lower or "credit" in text_lower or "jansamarth" in text_lower:
            if "credit-linked" in text_lower or "interest subsidy" in text_lower:
                scheme_type = SchemeTypeEnum.CREDIT_LINKED
            else:
                scheme_type = SchemeTypeEnum.REPAYABLE_LOAN

            # Check if a loan amount is explicitly mentioned (e.g. 10 lakh, 1 crore, 50,000)
            loan_match = re.search(r"(?:up to|maximum|upto)\s*(?:rs\.?|inr)?\s*([0-9,]+)\s*(lakh|crore)?", text_lower)
            if loan_match:
                try:
                    num_str = loan_match.group(1).replace(",", "")
                    base_val = float(num_str)
                    unit = loan_match.group(2)
                    if unit == "lakh":
                        max_loan_amount = base_val * 100_000
                    elif unit == "crore":
                        max_loan_amount = base_val * 10_000_000
                    else:
                        max_loan_amount = base_val
                except ValueError:
                    max_loan_amount = None
        elif "subsidy" in text_lower or "awas" in text_lower or "housing" in text_lower:
            scheme_type = SchemeTypeEnum.SUBSIDY
        elif "kisan" in text_lower or "samman nidhi" in text_lower or "income support" in text_lower or "dbt" in text_lower or "scheme" in text_lower or "yojana" in text_lower:
            scheme_type = SchemeTypeEnum.GRANT

        # Collect evidence excerpts from the cleaned page
        evidence_excerpts = cleaned_page.evidence_snippets[:5]
        if not evidence_excerpts and cleaned_page.paragraphs:
            evidence_excerpts = cleaned_page.paragraphs[:3]

        primary_excerpt = evidence_excerpts[0] if evidence_excerpts else cleaned_page.clean_markdown[:300]

        # Extract benefits from list items or bullet points
        benefits: list[str] = []
        for item in cleaned_page.list_items:
            if any(kw in item.lower() for kw in ["benefit", "subsidy", "financial", "rs.", "inr", "free", "support", "per year"]):
                benefits.append(item)
        if not benefits and cleaned_page.list_items:
            benefits = cleaned_page.list_items[:3]

        # Extract required documents
        required_docs: list[str] = []
        for item in cleaned_page.list_items:
            if any(kw in item.lower() for kw in ["document", "aadhaar", "pan", "certificate", "id proof", "income", "card"]):
                required_docs.append(item)

        # Look for official application / info URL among candidate links
        official_info_url = None
        official_app_url = None
        for link in cleaned_page.candidate_links:
            lt_lower = link.text.lower()
            if "apply" in lt_lower or "portal" in lt_lower or "form" in lt_lower:
                if not official_app_url:
                    official_app_url = link.url
            elif "guideline" in lt_lower or "scheme" in lt_lower or "about" in lt_lower:
                if not official_info_url:
                    official_info_url = link.url

        if not official_info_url:
            official_info_url = cleaned_page.source_url

        # Build candidate scheme
        candidate = CandidateScheme(
            title=title,
            description=(
                cleaned_page.paragraphs[0]
                if cleaned_page.paragraphs
                else f"Government initiative documented at {cleaned_page.source_url}"
            ),
            scheme_type=scheme_type,
            department=self._infer_department(text),
            state_applicability=self._infer_state(text),
            benefits=benefits[:5],
            eligibility_rules=self._infer_eligibility(text),
            required_documents=required_docs[:5],
            application_type="online_portal" if official_app_url else "onsite_enquiry",
            max_loan_amount=max_loan_amount,
            official_information_url=official_info_url,
            official_application_url=official_app_url,
            source_url=cleaned_page.source_url,
            evidence_excerpts=evidence_excerpts,
            extraction_status="extracted",
            extraction_notes="Extracted via MockLLMProvider (synthetic/test mode)",
            jurisdiction="Central" if "central" in text_lower or "india" in text_lower else "State",
            aliases=[],
            source_excerpt=primary_excerpt,
        )

        return [candidate]

    def _infer_department(self, text: str) -> str | None:
        dept_match = re.search(r"(?:Ministry of|Department of)\s+[A-Za-z\s&]+", text)
        if dept_match:
            return dept_match.group(0).strip()
        return None

    def _infer_state(self, text: str) -> str:
        indian_states = [
            "Andhra Pradesh", "Karnataka", "Tamil Nadu", "Maharashtra",
            "Uttar Pradesh", "Gujarat", "Rajasthan", "Madhya Pradesh",
            "Bihar", "West Bengal", "Kerala", "Telangana", "Punjab", "Haryana"
        ]
        for state in indian_states:
            if state.lower() in text.lower():
                return state
        return "All India"

    def _infer_eligibility(self, text: str) -> dict[str, Any]:
        rules = {}
        age_match = re.search(r"age\s*(?:between|of)?\s*(\d{1,2})\s*(?:to|-)\s*(\d{1,2})", text, re.IGNORECASE)
        if age_match:
            rules["min_age"] = int(age_match.group(1))
            rules["max_age"] = int(age_match.group(2))
        if "women" in text.lower() or "female" in text.lower():
            rules["gender"] = "Women"
        if "farmer" in text.lower():
            rules["occupation"] = "Farmer"
        return rules
