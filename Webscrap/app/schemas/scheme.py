"""Pydantic schemas for Schemes and Loans."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class SchemeBase(BaseModel):
    """Base schema attributes."""

    title: str
    description: str
    official_url: str | None = None
    department: str | None = None
    is_direct_apply: bool | None = None
    type: str | None = "scheme"
    category_id: int | None = None
    state_applicability: str | None = "All India"
    district_applicability: str | None = None
    benefits: list[str] | None = Field(default_factory=list)
    required_documents: list[str] | None = Field(default_factory=list)
    application_type: str | None = "onsite_enquiry"
    max_loan_amount: float | None = None
    eligibility_rules: dict[str, Any] | None = Field(default_factory=dict)
    is_active: bool | None = True
    source_name: str | None = None
    source_url: str | None = None
    official_information_url: str | None = None
    official_application_url: str | None = None
    link_status: str | None = "unverified"
    final_redirect_url: str | None = None
    verification_notes: str | None = None
    aliases: list[str] | None = Field(default_factory=list)
    jurisdiction: str | None = "Central"
    source_excerpt: str | None = None


class SchemeResponse(SchemeBase):
    """Full scheme response including database IDs, timestamps, and synthetic properties."""

    id: int
    created_at: datetime | None = None
    updated_at: datetime | None = None
    last_verified_at: datetime | None = None
    last_checked_at: datetime | None = None
    category: str | None = "General"
    key_benefit: str | None = None

    model_config = ConfigDict(from_attributes=True)
