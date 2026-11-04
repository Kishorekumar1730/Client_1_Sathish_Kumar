"""Pydantic schemas for the Government Source Registry."""

from pydantic import BaseModel, ConfigDict, Field


class GovernmentSource(BaseModel):
    """Metadata and operational configuration for a trusted government portal."""

    source_id: str = Field(description="Unique identifier for the source (e.g. 'myscheme')")
    name: str = Field(description="Display name of the government portal or department")
    domain: str = Field(description="Primary domain (e.g. 'myscheme.gov.in')")
    base_url: str = Field(description="Canonical base URL (e.g. 'https://www.myscheme.gov.in')")
    description: str = Field(description="Summary of welfare schemes covered by this source")
    department_or_ministry: str | None = Field(default=None, description="Responsible government ministry")
    category: str = Field(default="Welfare", description="Primary sector (e.g., Agriculture, Housing, Credit, Education)")
    tier: str = Field(default="Tier 1 — Primary official", description="Source hierarchy tier (Tier 1-4)")
    jurisdiction: str = Field(default="UNION", description="Jurisdiction: UNION, STATE, UNION_TERRITORY, etc.")
    source_type: str = Field(default="OFFICIAL_PORTAL", description="Type: MINISTRY_PORTAL, SCHEME_DIRECTORY, etc.")
    allowed_method: str = Field(default="SEED_AND_DIRECTORY", description="Allowed discovery method: SEED_PAGE, SITEMAP, FEED, etc.")
    policy_review_date: str | None = Field(default="2026-10-24", description="Date when source terms and robots.txt were verified")
    is_enabled: bool = Field(default=True, description="Whether automated collection from this source is currently active")
    rate_limit_delay: float = Field(default=1.0, ge=0.1, le=10.0, description="Minimum delay between requests (seconds)")
    allowed_subdomains: list[str] = Field(default_factory=list, description="Specific approved subdomains if applicable")
    last_checked_at: str | None = Field(default=None, description="ISO timestamp when source was last probed")
    notes: str | None = Field(default=None, description="Operational notes, robots.txt caveats, or crawl boundaries")

    model_config = ConfigDict(extra="ignore")


class SourceRegistrySummary(BaseModel):
    """Summary of registered and active sources."""

    total_sources: int
    active_sources: int
    approved_domains: list[str]

    model_config = ConfigDict(extra="ignore")
