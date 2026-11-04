from typing import Any

from pydantic import BaseModel


class SchemeBase(BaseModel):
    title: str
    type: str = "scheme"
    category_id: int | None = None
    category: str | None = None
    department: str | None = None
    state_applicability: str | None = None
    district_applicability: str | None = None
    description: str
    benefits: Any | None = None
    key_benefit: str | None = None
    required_documents: Any | None = None
    application_type: str | None = None
    official_url: str | None = None
    is_direct_apply: bool = False
    max_loan_amount: float | None = None
    eligibility_rules: dict[str, Any] | None = {}

    source_name: str | None = None
    source_url: str | None = None
    last_verified_at: Any | None = None

    # Official URL Verification Fields
    official_information_url: str | None = None
    official_application_url: str | None = None
    link_status: str | None = None
    last_checked_at: Any | None = None
    final_redirect_url: str | None = None
    verification_notes: str | None = None

    # Intelligence and Provenance
    aliases: list[str] | None = None
    jurisdiction: str | None = "Central"
    source_excerpt: str | None = None

    is_active: bool = True

class SchemeCreate(SchemeBase):
    pass

class SchemeUpdate(BaseModel):
    title: str | None = None
    type: str | None = None
    category_id: int | None = None
    category: str | None = None
    department: str | None = None
    state_applicability: str | None = None
    district_applicability: str | None = None
    description: str | None = None
    benefits: Any | None = None
    key_benefit: str | None = None
    required_documents: Any | None = None
    application_type: str | None = None
    official_url: str | None = None
    is_direct_apply: bool | None = None
    max_loan_amount: float | None = None
    eligibility_rules: dict[str, Any] | None = None
    source_name: str | None = None
    source_url: str | None = None
    last_verified_at: Any | None = None
    official_information_url: str | None = None
    official_application_url: str | None = None
    link_status: str | None = None
    last_checked_at: Any | None = None
    final_redirect_url: str | None = None
    verification_notes: str | None = None
    aliases: list[str] | None = None
    jurisdiction: str | None = None
    source_excerpt: str | None = None
    is_active: bool | None = None

class SchemeResponse(SchemeBase):
    id: int
    score: int | None = None
    match_reasons: list[str] | None = []
    status: str | None = None

    # Three-Tier Explainable Eligibility Classification
    eligibility_classification: str | None = "Eligible Based on Available Rules"
    classification_code: str | None = "ELIGIBLE" # ELIGIBLE, POTENTIALLY_ELIGIBLE, NOT_ELIGIBLE
    criteria_satisfied: list[str] | None = []
    criteria_unmet: list[str] | None = []
    missing_information: list[str] | None = []
    ai_explanation: str | None = None
    important_restrictions: list[str] | None = []

    class Config:
        from_attributes = True

class CategoryBase(BaseModel):
    name: str
    description: str | None = None
    is_active: bool = True

class CategoryResponse(CategoryBase):
    id: int

    class Config:
        from_attributes = True
