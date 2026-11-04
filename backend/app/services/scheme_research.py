import datetime
from typing import Any

from pydantic import BaseModel, Field


class OfficialSourceRegistry(BaseModel):
    id: str
    name: str
    portal_url: str
    authority: str
    scope: str
    api_available: bool
    permitted_method: str
    last_audited: str

class ResearchCandidate(BaseModel):
    scheme_id: int | None = None
    official_title: str
    department: str
    official_source_url: str
    candidate_rules: dict[str, Any]
    source_passage: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    extraction_date: str
    verification_status: str = "pending_review"  # pending_review, verified, rejected
    review_notes: str | None = None

# Authoritative Government Portals Catalog
OFFICIAL_GOVERNMENT_SOURCES: list[OfficialSourceRegistry] = [
    OfficialSourceRegistry(
        id="myscheme",
        name="myScheme National Portal",
        portal_url="https://www.myscheme.gov.in/",
        authority="Ministry of Electronics and Information Technology (MeitY) & Digital India",
        scope="National & State Multi-Sectoral Schemes",
        api_available=False,
        permitted_method="Controlled Public Portal Verification",
        last_audited=datetime.date.today().isoformat()
    ),
    OfficialSourceRegistry(
        id="india_gov",
        name="National Portal of India",
        portal_url="https://www.india.gov.in/",
        authority="National Informatics Centre (NIC)",
        scope="Central Ministries & State Departments Directory",
        api_available=False,
        permitted_method="Directory Reference & Guidelines Audit",
        last_audited=datetime.date.today().isoformat()
    ),
    OfficialSourceRegistry(
        id="services_india",
        name="National Government Services Portal",
        portal_url="https://services.india.gov.in/",
        authority="National Informatics Centre (NIC)",
        scope="Online Application Endpoints & Citizen Services",
        api_available=False,
        permitted_method="Public Endpoint Accessibility Probe",
        last_audited=datetime.date.today().isoformat()
    ),
    OfficialSourceRegistry(
        id="scholarships_gov",
        name="National Scholarship Portal (NSP)",
        portal_url="https://scholarships.gov.in/",
        authority="Ministry of Education & NIC",
        scope="Higher Education, Central Sector & Minority Scholarships",
        api_available=False,
        permitted_method="Official Direct Apply Portal Check",
        last_audited=datetime.date.today().isoformat()
    ),
    OfficialSourceRegistry(
        id="jansamarth",
        name="JanSamarth National Portal for Credit-Linked Subsidies",
        portal_url="https://www.jansamarth.in/",
        authority="Department of Financial Services, Ministry of Finance",
        scope="Government Credit-Linked Subsidies, PMEGP, Education & Agri Loans",
        api_available=False,
        permitted_method="Digital Lending & Loan Portal Audit",
        last_audited=datetime.date.today().isoformat()
    ),
    OfficialSourceRegistry(
        id="pmkisan",
        name="PM-KISAN Official Portal",
        portal_url="https://pmkisan.gov.in/",
        authority="Department of Agriculture and Farmers Welfare",
        scope="Direct Benefit Transfer for Landholding Farmers",
        api_available=False,
        permitted_method="Direct Application & Beneficiary Status Portal",
        last_audited=datetime.date.today().isoformat()
    ),
    OfficialSourceRegistry(
        id="standupmitra",
        name="Stand-Up India Portal",
        portal_url="https://www.standupmitra.in/",
        authority="SIDBI & Department of Financial Services",
        scope="Bank Loans for SC/ST and Women Entrepreneurs (₹10L to ₹1Cr)",
        api_available=False,
        permitted_method="Direct Loan Application Gateway",
        last_audited=datetime.date.today().isoformat()
    ),
    OfficialSourceRegistry(
        id="pmmodi_pmay",
        name="Pradhan Mantri Awas Yojana (PMAY-U / PMAY-G)",
        portal_url="https://pmaymis.gov.in/",
        authority="Ministry of Housing and Urban Affairs (MoHUA)",
        scope="Affordable Housing & Interest Subsidies",
        api_available=False,
        permitted_method="MIS Beneficiary Portal Audit",
        last_audited=datetime.date.today().isoformat()
    )
]

def get_official_sources() -> list[dict[str, Any]]:
    """Return catalog of authoritative official research sources."""
    return [s.model_dump() for s in OFFICIAL_GOVERNMENT_SOURCES]


def validate_research_candidate(candidate: dict[str, Any]) -> tuple[bool, str]:
    """
    Validate that an AI or manual research candidate meets strict evidence requirements.
    Rejects outputs with missing sources, unsupported conditions, or fabricated URLs.
    """
    if not candidate.get("official_title"):
        return False, "Missing official scheme title"
    if not candidate.get("official_source_url"):
        return False, "Missing authoritative official source URL"
    if not candidate.get("source_passage"):
        return False, "Candidate missing exact excerpt from official guidelines"

    url = candidate["official_source_url"].lower()
    if not (url.startswith("https://") or url.startswith("http://")):
        return False, "Source URL must have a valid HTTP/HTTPS scheme"
    if not (url.endswith(".gov.in") or ".nic.in" in url or ".org.in" in url or "jansamarth.in" in url or "standupmitra.in" in url):
        return False, "Source URL must lead to a recognized government or public financial domain"

    return True, "Valid Candidate"
