"""Tests for Government Source Registry, domain allowlist, and metadata management."""

from app.agent.registry import SourceRegistry


def test_default_sources_registered():
    """Verify all 8 initial candidate sources from Phase 2A specification are loaded."""
    registry = SourceRegistry()
    sources = registry.get_all_sources()
    assert len(sources) >= 8

    domains = {s.domain for s in sources}
    expected_domains = {
        "myscheme.gov.in",
        "india.gov.in",
        "services.india.gov.in",
        "scholarships.gov.in",
        "jansamarth.in",
        "pmkisan.gov.in",
        "standupmitra.in",
        "pmaymis.gov.in",
    }
    assert expected_domains.issubset(domains)


def test_source_lookup_by_domain_and_url():
    """Verify registry resolves source by domain, subdomain, and full URL."""
    registry = SourceRegistry()

    src1 = registry.get_source_by_domain("myscheme.gov.in")
    assert src1 is not None
    assert src1.source_id == "myscheme"

    src2 = registry.get_source_by_domain("https://www.myscheme.gov.in/schemes/pm-kisan")
    assert src2 is not None
    assert src2.source_id == "myscheme"

    src3 = registry.get_source_by_domain("nonexistent-portal.xyz")
    assert src3 is None


def test_enable_and_disable_source():
    """Verify sources can be toggled without affecting other sources."""
    registry = SourceRegistry()
    assert registry.disable_source("pmkisan") is True

    src = registry.get_source_by_id("pmkisan")
    assert src is not None
    assert src.is_enabled is False

    active = registry.get_active_sources()
    assert not any(s.source_id == "pmkisan" for s in active)

    assert registry.enable_source("pmkisan") is True
    assert registry.get_source_by_id("pmkisan").is_enabled is True


def test_domain_allowlist_enforcement():
    """Verify approved domains and government TLDs are approved, while commercial domains are blocked."""
    registry = SourceRegistry()

    assert registry.is_domain_approved("myscheme.gov.in") is True
    assert registry.is_domain_approved("https://jansamarth.in/apply") is True
    assert registry.is_domain_approved("subdomain.india.gov.in") is True
    assert registry.is_domain_approved("rural.nic.in") is True  # legitimate NIC domain

    assert registry.is_domain_approved("random-untrusted-site.com") is False
    assert registry.is_domain_approved("phishing-myscheme.gov.com") is False


def test_source_hierarchy_tiers_and_jurisdictions():
    """Verify Section 3 source hierarchy tiers, jurisdictions, and policy states."""
    registry = SourceRegistry()
    sources = registry.get_all_sources()

    tiers = {s.tier for s in sources}
    assert "Tier 1 — Primary official" in tiers
    assert "Tier 2 — Authorized institutional" in tiers
    assert "Tier 3 — Trusted discovery index" in tiers

    jurisdictions = {s.jurisdiction for s in sources}
    assert "UNION" in jurisdictions
    assert "STATE" in jurisdictions
    assert "UNION_TERRITORY" in jurisdictions

    for s in sources:
        assert s.policy_review_date is not None
        assert s.allowed_method is not None
        assert s.source_type is not None
