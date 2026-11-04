from typing import Any

from pydantic import BaseModel, Field


class UserProfileBase(BaseModel):
    full_name: str | None = "Applicant"
    age: int | None = 25
    gender: str | None = None
    state: str | None = None
    district: str | None = None
    annual_income: float | None = 0.0
    social_category: str | None = None
    occupation: str | None = None
    loan_amount: float | None = None

    # Inclusive Persona & Adaptive Criteria
    categories: list[str] | None = Field(default_factory=list)
    residence_area: str | None = None  # Rural / Urban

    # Conditional Category Details
    education_level: str | None = None
    course_type: str | None = None
    institution_type: str | None = None

    farmer_details: dict[str, Any] | None = Field(default_factory=dict)
    business_details: dict[str, Any] | None = Field(default_factory=dict)
    disability_details: dict[str, Any] | None = Field(default_factory=dict)
    housing_details: dict[str, Any] | None = Field(default_factory=dict)

    # Financial Assistance Goals
    assistance_goals: list[str] | None = Field(default_factory=list)
