"""Government Source Registry for GovSchemes AI Agent.

Maintains approved public government portals, operational metadata, enable/disable status,
and approved-domain allowlists to restrict URL discovery and web fetching.
"""

import urllib.parse

from app.core.logging import get_logger
from app.schemas.registry import GovernmentSource, SourceRegistrySummary

logger = get_logger(__name__)

# Initial candidate government sources specified in Phase 2A Section 8 & Section 3
DEFAULT_GOVERNMENT_SOURCES: list[GovernmentSource] = [
    GovernmentSource(
        source_id="myscheme",
        name="myScheme National Portal",
        domain="myscheme.gov.in",
        base_url="https://www.myscheme.gov.in",
        description="Unified platform offering discovery of central and state government schemes across multiple citizen categories.",
        department_or_ministry="Ministry of Electronics and Information Technology (MeitY)",
        category="Welfare & Citizen Services",
        tier="Tier 3 — Trusted discovery index",
        jurisdiction="UNION",
        source_type="SCHEME_DIRECTORY",
        allowed_method="SEED_PAGE_AND_DIRECTORY",
        policy_review_date="2026-10-24",
        is_enabled=True,
        rate_limit_delay=1.5,
        allowed_subdomains=["www.myscheme.gov.in", "myscheme.gov.in"],
        notes="Official scheme directory with structured categories and benefit documentation.",
    ),
    GovernmentSource(
        source_id="india_gov",
        name="National Portal of India",
        domain="india.gov.in",
        base_url="https://www.india.gov.in",
        description="Single-window access to information and services provided by the Government of India.",
        department_or_ministry="National Informatics Centre (NIC)",
        category="General Governance",
        tier="Tier 1 — Primary official",
        jurisdiction="UNION",
        source_type="NATIONAL_GATEWAY",
        allowed_method="SEED_PAGE",
        policy_review_date="2026-10-24",
        is_enabled=True,
        rate_limit_delay=1.0,
        allowed_subdomains=["www.india.gov.in", "india.gov.in"],
        notes="Primary central government information gateway.",
    ),
    GovernmentSource(
        source_id="services_india",
        name="National Government Services Portal",
        domain="services.india.gov.in",
        base_url="https://services.india.gov.in",
        description="Access point for citizen-facing digital services, welfare forms, and state-level e-governance.",
        department_or_ministry="National Informatics Centre (NIC)",
        category="Citizen Services",
        tier="Tier 1 — Primary official",
        jurisdiction="UNION",
        source_type="SERVICE_DIRECTORY",
        allowed_method="DIRECTORY",
        policy_review_date="2026-10-24",
        is_enabled=True,
        rate_limit_delay=1.0,
        allowed_subdomains=["services.india.gov.in"],
        notes="Index of official state and central service links.",
    ),
    GovernmentSource(
        source_id="scholarships_gov",
        name="National Scholarship Portal",
        domain="scholarships.gov.in",
        base_url="https://scholarships.gov.in",
        description="Dedicated scholarship distribution and application portal for students across India.",
        department_or_ministry="Ministry of Electronics and Information Technology (MeitY)",
        category="Education & Scholarships",
        tier="Tier 1 — Primary official",
        jurisdiction="UNION",
        source_type="SCHOLARSHIP_PORTAL",
        allowed_method="PORTAL",
        policy_review_date="2026-10-24",
        is_enabled=True,
        rate_limit_delay=1.5,
        allowed_subdomains=["scholarships.gov.in"],
        notes="Educational grants, pre-matric, and post-matric scholarship schemes.",
    ),
    GovernmentSource(
        source_id="jansamarth",
        name="JanSamarth Credit-Linked Schemes Portal",
        domain="jansamarth.in",
        base_url="https://www.jansamarth.in",
        description="National platform linking citizen loan applications with credit-linked government subsidy schemes.",
        department_or_ministry="Ministry of Finance",
        category="Financial Services & Subsidized Loans",
        tier="Tier 2 — Authorized institutional",
        jurisdiction="UNION",
        source_type="CREDIT_FINANCING_PORTAL",
        allowed_method="PORTAL",
        policy_review_date="2026-10-24",
        is_enabled=True,
        rate_limit_delay=1.5,
        allowed_subdomains=["www.jansamarth.in", "jansamarth.in"],
        notes="Subsidized business, education, agriculture, and livelihood loans.",
    ),
    GovernmentSource(
        source_id="pmkisan",
        name="PM-KISAN Samman Nidhi Portal",
        domain="pmkisan.gov.in",
        base_url="https://pmkisan.gov.in",
        description="Direct income support scheme portal for small and marginal landholder farmer families.",
        department_or_ministry="Ministry of Agriculture and Farmers Welfare",
        category="Agriculture",
        tier="Tier 1 — Primary official",
        jurisdiction="UNION",
        source_type="DIRECT_BENEFIT_PORTAL",
        allowed_method="PORTAL",
        policy_review_date="2026-10-24",
        is_enabled=True,
        rate_limit_delay=1.0,
        allowed_subdomains=["pmkisan.gov.in"],
        notes="Direct Benefit Transfer (DBT) income support documentation.",
    ),
    GovernmentSource(
        source_id="standupmitra",
        name="Stand-Up India Mitra Portal",
        domain="standupmitra.in",
        base_url="https://www.standupmitra.in",
        description="Promoting entrepreneurship among SC/ST and Women by facilitating bank loans between 10 lakh and 1 crore.",
        department_or_ministry="Department of Financial Services (DFS), Ministry of Finance",
        category="Business & Entrepreneurship Loans",
        tier="Tier 2 — Authorized institutional",
        jurisdiction="UNION",
        source_type="INSTITUTIONAL_LENDER",
        allowed_method="PORTAL",
        policy_review_date="2026-10-24",
        is_enabled=True,
        rate_limit_delay=1.5,
        allowed_subdomains=["www.standupmitra.in", "standupmitra.in"],
        notes="Specialized enterprise loan scheme for marginalized entrepreneurs.",
    ),
    GovernmentSource(
        source_id="pmaymis",
        name="Pradhan Mantri Awas Yojana (Urban) MIS",
        domain="pmaymis.gov.in",
        base_url="https://pmaymis.gov.in",
        description="Housing for All Urban mission portal tracking housing subsidies, credit-linked subsidies, and guidelines.",
        department_or_ministry="Ministry of Housing and Urban Affairs",
        category="Housing",
        tier="Tier 1 — Primary official",
        jurisdiction="UNION",
        source_type="HOUSING_PORTAL",
        allowed_method="PORTAL",
        policy_review_date="2026-10-24",
        is_enabled=True,
        rate_limit_delay=1.0,
        allowed_subdomains=["pmaymis.gov.in"],
        notes="Urban affordable housing and interest subsidy guidelines.",
    ),
    GovernmentSource(
        source_id="tn_gov_schemes",
        name="Tamil Nadu Social Welfare Portal",
        domain="tnsocialwelfare.tn.gov.in",
        base_url="https://tnsocialwelfare.tn.gov.in",
        description="Official welfare schemes portal of the Government of Tamil Nadu for women, children, and senior citizens.",
        department_or_ministry="Social Welfare and Women Empowerment Department, Government of Tamil Nadu",
        category="State Welfare Schemes",
        tier="Tier 1 — Primary official",
        jurisdiction="STATE",
        source_type="STATE_WELFARE_PORTAL",
        allowed_method="PORTAL",
        policy_review_date="2026-10-24",
        is_enabled=True,
        rate_limit_delay=1.5,
        allowed_subdomains=["tnsocialwelfare.tn.gov.in"],
        notes="State government marriage assistance, girl child protection, and pension schemes.",
    ),
    GovernmentSource(
        source_id="karnataka_sevasindhu",
        name="Karnataka Seva Sindhu Portal",
        domain="sevasindhu.karnataka.gov.in",
        base_url="https://sevasindhu.karnataka.gov.in",
        description="Integrated citizen service and guarantee welfare scheme portal of the Government of Karnataka.",
        department_or_ministry="Department of Personnel and Administrative Reforms (e-Governance), Government of Karnataka",
        category="State Citizen Services",
        tier="Tier 1 — Primary official",
        jurisdiction="STATE",
        source_type="STATE_SERVICE_PORTAL",
        allowed_method="PORTAL",
        policy_review_date="2026-10-24",
        is_enabled=True,
        rate_limit_delay=1.5,
        allowed_subdomains=["sevasindhu.karnataka.gov.in"],
        notes="Gruha Lakshmi, Yuva Nidhi, Shakti, and other state welfare schemes.",
    ),
    GovernmentSource(
        source_id="delhi_edistrict",
        name="Delhi e-District Citizen Services",
        domain="edistrict.delhigovt.nic.in",
        base_url="https://edistrict.delhigovt.nic.in",
        description="Official portal for citizen services, welfare assistance, and certificates in the National Capital Territory of Delhi.",
        department_or_ministry="Revenue Department, Government of NCT of Delhi",
        category="Union Territory Services",
        tier="Tier 1 — Primary official",
        jurisdiction="UNION_TERRITORY",
        source_type="UT_SERVICE_PORTAL",
        allowed_method="PORTAL",
        policy_review_date="2026-10-24",
        is_enabled=True,
        rate_limit_delay=1.5,
        allowed_subdomains=["edistrict.delhigovt.nic.in"],
        notes="Delhi state financial assistance and welfare pension schemes.",
    ),
]


class SourceRegistry:
    """In-memory registry and policy manager for approved government web sources."""

    def __init__(self, sources: list[GovernmentSource] | None = None):
        self._sources: dict[str, GovernmentSource] = {}
        for src in (sources or DEFAULT_GOVERNMENT_SOURCES):
            self._sources[src.source_id] = src.model_copy()

    def get_all_sources(self) -> list[GovernmentSource]:
        """Return all registered sources."""
        return list(self._sources.values())

    def get_active_sources(self) -> list[GovernmentSource]:
        """Return currently enabled sources."""
        return [s for s in self._sources.values() if s.is_enabled]

    def get_source_by_id(self, source_id: str) -> GovernmentSource | None:
        """Fetch a specific source by its identifier."""
        return self._sources.get(source_id)

    def get_source_by_domain(self, domain_or_url: str) -> GovernmentSource | None:
        """Find a source matching a given hostname or URL."""
        hostname = self._extract_hostname(domain_or_url)
        for src in self._sources.values():
            if src.domain == hostname or hostname in src.allowed_subdomains or hostname.endswith(f".{src.domain}"):
                return src
        return None

    def enable_source(self, source_id: str) -> bool:
        """Enable automated collection for a source."""
        if source_id in self._sources:
            self._sources[source_id].is_enabled = True
            logger.info("Source '%s' enabled", source_id)
            return True
        return False

    def disable_source(self, source_id: str) -> bool:
        """Disable automated collection for a source."""
        if source_id in self._sources:
            self._sources[source_id].is_enabled = False
            logger.info("Source '%s' disabled", source_id)
            return True
        return False

    def get_approved_domain_allowlist(self) -> set[str]:
        """Return the set of approved domains and subdomains from all enabled sources."""
        allowed: set[str] = set()
        for src in self._sources.values():
            if src.is_enabled:
                allowed.add(src.domain)
                for sub in src.allowed_subdomains:
                    allowed.add(sub)
        return allowed

    def is_domain_approved(self, domain_or_url: str) -> bool:
        """Verify whether a target domain is approved for crawling/fetching.

        Permits approved candidate domains and trusted Indian government domains (.gov.in, .nic.in).
        """
        hostname = self._extract_hostname(domain_or_url)
        if not hostname:
            return False

        # Direct match in approved list
        approved = self.get_approved_domain_allowlist()
        if hostname in approved:
            return True

        # Subdomain of an approved domain
        for domain in approved:
            if hostname.endswith(f".{domain}"):
                return True

        # Legitimate government domains in India: .gov.in and .nic.in
        if hostname.endswith(".gov.in") or hostname.endswith(".nic.in"):
            return True

        return False

    def get_rate_limit_delay(self, domain_or_url: str) -> float:
        """Retrieve the configured per-domain rate limit delay in seconds."""
        src = self.get_source_by_domain(domain_or_url)
        if src:
            return src.rate_limit_delay
        return 1.0

    def get_summary(self) -> SourceRegistrySummary:
        """Return aggregate summary metrics."""
        all_sources = self.get_all_sources()
        active_sources = self.get_active_sources()
        return SourceRegistrySummary(
            total_sources=len(all_sources),
            active_sources=len(active_sources),
            approved_domains=sorted(list(self.get_approved_domain_allowlist())),
        )

    @staticmethod
    def _extract_hostname(domain_or_url: str) -> str:
        """Extract lowercase normalized hostname from domain or URL string."""
        if not domain_or_url:
            return ""
        domain_or_url = domain_or_url.strip().lower()
        if "://" in domain_or_url:
            parsed = urllib.parse.urlsplit(domain_or_url)
            return parsed.hostname or ""
        # Could be "domain.gov.in/path"
        return domain_or_url.split("/")[0].split(":")[0]


# Global singleton instance
default_source_registry = SourceRegistry()
