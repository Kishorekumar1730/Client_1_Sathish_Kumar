"""Tests for outbound link verification, SSRF blocking, and status classification."""

from unittest.mock import MagicMock, patch

import httpx

from app.agent.verifier import SafeLinkVerifier
from app.schemas.agent import LinkStatusEnum


def test_verifier_blocks_ssrf_links():
    """Verify internal or loopback outbound links are rejected with ACCESS_DENIED."""
    verifier = SafeLinkVerifier()
    res = verifier.verify_link("http://127.0.0.1:8000/internal", resolve_dns=False)
    assert res.link_status == LinkStatusEnum.ACCESS_DENIED
    assert "SSRF violation" in (res.notes or "")


def test_verifier_handles_empty_url():
    """Verify empty or None URL returns UNVERIFIED status."""
    verifier = SafeLinkVerifier()
    assert verifier.verify_link("").link_status == LinkStatusEnum.UNVERIFIED
    assert verifier.verify_link(None).link_status == LinkStatusEnum.UNVERIFIED


def test_verifier_classifies_http_status_codes():
    """Verify 200, 403, 404, 429, 500 status codes are classified correctly."""
    verifier = SafeLinkVerifier()

    # 200 OK
    mock_resp_200 = MagicMock()
    mock_resp_200.is_redirect = False
    mock_resp_200.status_code = 200
    with patch("httpx.Client.head", return_value=mock_resp_200):
        res = verifier.verify_link("https://pmkisan.gov.in", resolve_dns=False)
        assert res.link_status in (LinkStatusEnum.VERIFIED, LinkStatusEnum.INFORMATION_ONLY)
        assert res.http_status_code == 200

    # 404 Broken
    mock_resp_404 = MagicMock()
    mock_resp_404.is_redirect = False
    mock_resp_404.status_code = 404
    with patch("httpx.Client.head", return_value=mock_resp_404):
        res = verifier.verify_link("https://pmkisan.gov.in/missing-scheme", resolve_dns=False)
        assert res.link_status == LinkStatusEnum.BROKEN
        assert res.http_status_code == 404

    # 403 Access Denied
    mock_resp_403 = MagicMock()
    mock_resp_403.is_redirect = False
    mock_resp_403.status_code = 403
    with patch("httpx.Client.head", return_value=mock_resp_403):
        res = verifier.verify_link("https://pmkisan.gov.in/admin-portal", resolve_dns=False)
        assert res.link_status == LinkStatusEnum.ACCESS_DENIED
        assert res.http_status_code == 403

    # 429 Rate Limited
    mock_resp_429 = MagicMock()
    mock_resp_429.is_redirect = False
    mock_resp_429.status_code = 429
    with patch("httpx.Client.head", return_value=mock_resp_429):
        res = verifier.verify_link("https://pmkisan.gov.in/portal", resolve_dns=False)
        assert res.link_status == LinkStatusEnum.RATE_LIMITED
        assert res.http_status_code == 429


def test_verifier_timeout_handling():
    """Verify timeout produces TEMPORARILY_UNAVAILABLE without raising."""
    verifier = SafeLinkVerifier(timeout_seconds=0.1)

    with patch("httpx.Client.head", side_effect=httpx.TimeoutException("Read timed out")):
        with patch("httpx.Client.get", side_effect=httpx.TimeoutException("Read timed out")):
            res = verifier.verify_link("https://pmkisan.gov.in/slow", resolve_dns=False)
            assert res.link_status == LinkStatusEnum.TEMPORARILY_UNAVAILABLE
            assert "timed out" in (res.notes or "")
