"""Pydantic schemas for Categories."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CategoryBase(BaseModel):
    """Base category attributes."""

    name: str
    description: str | None = None
    is_active: bool = True


class CategoryResponse(CategoryBase):
    """Public category response schema."""

    id: int
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
