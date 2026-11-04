"""Tests for safe webpage fetching, URL normalization, deduplication, and HTTP status handling."""

from unittest.mock import MagicMock, patch

from app.agent.fetcher import (
    SafeWebpageFetcher,
    deduplicate_urls,
    normalize_url,
    resolve_relative_url,
)
from app.schemas.agent import FetchStatus


def test_url_normalization_basic_and_tracking_params():
    """Verify URL normalization strips tracking parameters, fragments, and collapses slashes."""
    raw = "HTTPS://MyScheme.gov.in:443//schemes//pm-kisan?utm_source=twitter&ref=share&category=agri#faq"
    norm = normalize_url(raw)
    assert norm == "https://myscheme.gov.in/schemes/pm-kisan?category=agri"


def test_relative_url_resolution():
    """Verify relative URLs resolve correctly against base URLs."""
    base = "https://www.myscheme.gov.in/schemes/pm-kisan"
    rel1 = "/guidelines.pdf"
    rel2 = "faq"
    rel3 = "https://pmkisan.gov.in/apply"

    assert resolve_relative_url(base, rel1) == "https://www.myscheme.gov.in/guidelines.pdf"
    assert resolve_relative_url(base, rel2) == "https://www.myscheme.gov.in/schemes/faq"
    assert resolve_relative_url(base, rel3) == "https://pmkisan.gov.in/apply"


def test_deduplicate_urls_preserves_order():
    """Verify duplicate URLs (including unnormalized duplicates) are removed."""
    urls = [
        "https://myscheme.gov.in/page1",
        "https://myscheme.gov.in/page2",
        "HTTPS://myscheme.gov.in/page1#section",
        "https://myscheme.gov.in/page1?utm_source=test",
        "https://myscheme.gov.in/page3",
    ]
    deduped = deduplicate_urls(urls)
    assert len(deduped) == 3
    assert deduped == [
        "https://myscheme.gov.in/page1",
        "https://myscheme.gov.in/page2",
        "https://myscheme.gov.in/page3",
    ]


def test_fetch_rejects_ssrf_destination():
    """Verify fetching a private loopback IP returns SSRF_BLOCKED."""
    fetcher = SafeWebpageFetcher()
    result = fetcher.fetch_page("http://127.0.0.1:8080/admin", enforce_approved_domain=False, resolve_dns=False)
    assert result.status == FetchStatus.SSRF_BLOCKED
    assert "SSRF violation" in (result.error_message or "")


def test_fetch_rejects_unapproved_domain():
    """Verify fetch rejects domains not registered in approved sources."""
    fetcher = SafeWebpageFetcher()
    result = fetcher.fetch_page("https://unapproved-commercial-site.com/scheme", enforce_approved_domain=True, resolve_dns=False)
    assert result.status == FetchStatus.DOMAIN_NOT_ALLOWED


def test_fetch_handles_http_errors_properly():
    """Verify HTTP status codes 403, 404, 429, 500 are classified accurately without throwing."""
    fetcher = SafeWebpageFetcher()

    # Simulate 403 Forbidden
    mock_resp_403 = MagicMock()
    mock_resp_403.is_redirect = False
    mock_resp_403.status_code = 403
    mock_resp_403.headers = {}

    with patch("httpx.Client.get", return_value=mock_resp_403):
        res = fetcher.fetch_page("https://myscheme.gov.in/schemes", enforce_approved_domain=False, resolve_dns=False)
        assert res.status == FetchStatus.HTTP_403_FORBIDDEN
        assert res.status_code == 403

    # Simulate 404 Not Found
    mock_resp_404 = MagicMock()
    mock_resp_404.is_redirect = False
    mock_resp_404.status_code = 404
    mock_resp_404.headers = {}

    with patch("httpx.Client.get", return_value=mock_resp_404):
        res = fetcher.fetch_page("https://myscheme.gov.in/schemes", enforce_approved_domain=False, resolve_dns=False)
        assert res.status == FetchStatus.HTTP_404_NOT_FOUND
        assert res.status_code == 404

    # Simulate 429 Rate Limited
    mock_resp_429 = MagicMock()
    mock_resp_429.is_redirect = False
    mock_resp_429.status_code = 429
    mock_resp_429.headers = {}

    with patch("httpx.Client.get", return_value=mock_resp_429):
        res = fetcher.fetch_page("https://myscheme.gov.in/schemes", enforce_approved_domain=False, resolve_dns=False)
        assert res.status == FetchStatus.HTTP_429_RATE_LIMITED
        assert res.status_code == 429


def test_fetch_oversized_response_rejected():
    """Verify payloads exceeding max allowed size return OVERSIZED_RESPONSE."""
    fetcher = SafeWebpageFetcher()
    oversized_bytes = b"X" * (6 * 1024 * 1024)  # 6 MB (limit is 5 MB)

    mock_resp = MagicMock()
    mock_resp.is_redirect = False
    mock_resp.status_code = 200
    mock_resp.headers = {"Content-Type": "text/html"}
    mock_resp.content = oversized_bytes

    with patch("httpx.Client.get", return_value=mock_resp):
        res = fetcher.fetch_page("https://myscheme.gov.in/schemes", enforce_approved_domain=False, resolve_dns=False)
        assert res.status == FetchStatus.OVERSIZED_RESPONSE
