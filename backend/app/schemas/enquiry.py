from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class EnquiryBase(BaseModel):
    scheme_id: str = Field(..., alias="schemeId")
    full_name: str = Field(..., alias="fullName", min_length=2)
    phone: str = Field(..., pattern=r"^[0-9]{10}$")
    email: str | None = None
    location: str = Field(..., min_length=2)
    requested_amount: float | None = Field(None, alias="requestedAmount")
    additional_notes: str | None = Field(None, alias="additionalNotes")

    model_config = ConfigDict(populate_by_name=True)


class EnquiryCreate(EnquiryBase):
    pass


class EnquiryResponse(BaseModel):
    enquiry_id: int
    status: str
    message: str

    model_config = ConfigDict(from_attributes=True)


class EnquiryAdminResponse(BaseModel):
    id: int
    scheme_id: int | None = None
    scheme_title: str | None = None
    full_name: str
    phone: str | None = None
    email: str | None = None
    location: str | None = None
    requested_amount: float | None = None
    additional_notes: str | None = None
    status: str
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
