from typing import Any

from pydantic import BaseModel, Field

from app.schemas.scheme import SchemeResponse


class RecommendationRequest(BaseModel):
    full_name: str | None = Field("Applicant", alias="fullName")
    age: int | None = Field(25, ge=0, le=120)
    gender: str | None = None
    state: str | None = None
    district: str | None = None
    annual_income: float | None = Field(0.0, alias="annualIncome", ge=0)
    social_category: str | None = Field(None, alias="socialCategory")
    occupation: str | None = None
    loan_amount: float | None = Field(None, alias="loanAmountRequested")
    desired_support: str | None = Field(None, alias="desiredSupport")

    # Adaptive Persona and Category Selections
    categories: list[str] | None = Field(default_factory=list)
    residence_area: str | None = Field(None, alias="residenceArea")

    # Conditional Category Fields
    education_level: str | None = Field(None, alias="educationLevel")
    course_type: str | None = Field(None, alias="courseType")
    institution_type: str | None = Field(None, alias="institutionType")

    farmer_details: dict[str, Any] | None = Field(default_factory=dict, alias="farmerDetails")
    business_details: dict[str, Any] | None = Field(default_factory=dict, alias="businessDetails")
    disability_details: dict[str, Any] | None = Field(default_factory=dict, alias="disabilityDetails")
    housing_details: dict[str, Any] | None = Field(default_factory=dict, alias="housingDetails")

    # Financial Assistance Goals
    assistance_goals: list[str] | None = Field(default_factory=list, alias="assistanceGoals")

    class Config:
        populate_by_name = True

class RecommendationResponse(BaseModel):
    results: list[SchemeResponse]
    total_matches: int
    eligible_count: int | None = 0
    potentially_eligible_count: int | None = 0
    not_eligible_count: int | None = 0
    assessed_categories: list[str] | None = Field(default_factory=list)
    ai_summary: str | None = None

