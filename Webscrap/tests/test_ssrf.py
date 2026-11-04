"""Automated security tests for SSRF protection and URL validation."""

import ipaddress

import pytest

from app.agent.ssrf import is_ip_address_blocked, validate_url_ssrf_safety
from app.core.errors import SSRFProtectionError


def test_ssrf_blocks_loopback_ips():
    """Verify loopback addresses are blocked unconditionally."""
    for host in ["127.0.0.1", "127.0.0.2", "127.1.2.3", "localhost"]:
        with pytest.raises(SSRFProtectionError):
            validate_url_ssrf_safety(f"http://{host}/admin", resolve_dns=True)


def test_ssrf_blocks_private_rfc1918_ips():
    """Verify RFC 1918 private subnets are blocked."""
    private_ips = [
        "10.0.0.1",
        "10.254.0.1",
        "172.16.0.1",
        "172.31.255.254",
        "192.168.1.1",
        "192.168.100.50",
    ]
    for ip in private_ips:
        with pytest.raises(SSRFProtectionError):
            validate_url_ssrf_safety(f"http://{ip}/api", resolve_dns=False)


def test_ssrf_blocks_cloud_metadata():
    """Verify AWS, GCP, Azure, and Alibaba metadata endpoints are blocked."""
    metadata_targets = [
        "169.254.169.254",
        "metadata.google.internal",
        "instance-data",
        "169.254.170.2",
        "100.100.100.200",
    ]
    for target in metadata_targets:
        with pytest.raises(SSRFProtectionError):
            validate_url_ssrf_safety(f"http://{target}/latest/meta-data/", resolve_dns=False)


def test_ssrf_blocks_prohibited_schemes():
    """Verify non-HTTP/HTTPS schemes (file, ftp, gopher) are rejected."""
    prohibited = [
        "file:///etc/passwd",
        "ftp://example.com/file.txt",
        "gopher://example.com/",
        "data:text/html,<script>alert(1)</script>",
    ]
    for url in prohibited:
        with pytest.raises(SSRFProtectionError):
            validate_url_ssrf_safety(url, resolve_dns=False)


def test_ssrf_blocks_ipv6_loopback():
    """Verify IPv6 loopback and ULA addresses are blocked."""
    assert is_ip_address_blocked(ipaddress.ip_address("::1"))
    assert is_ip_address_blocked(ipaddress.ip_address("fc00::1"))
    assert is_ip_address_blocked(ipaddress.ip_address("fe80::1"))


def test_ssrf_allows_public_domain_without_dns_resolution():
    """Verify safe public domains pass syntax and direct IP checks."""
    result = validate_url_ssrf_safety("https://myscheme.gov.in/schemes", resolve_dns=False)
    assert result.is_safe is True
    assert result.hostname == "myscheme.gov.in"


def test_ssrf_handles_nat64_addresses():
    """Verify RFC 6052 NAT64 addresses block embedded private IPs but permit embedded public IPs."""
    # 64:ff9b::7f00:1 embeds 127.0.0.1 (loopback) -> must be blocked
    assert is_ip_address_blocked(ipaddress.ip_address("64:ff9b::7f00:1")) is True
    # 64:ff9b::0a00:1 embeds 10.0.0.1 (RFC 1918 private) -> must be blocked
    assert is_ip_address_blocked(ipaddress.ip_address("64:ff9b::0a00:1")) is True
    # 64:ff9b::a9fe:a9fe embeds 169.254.169.254 (cloud metadata) -> must be blocked
    assert is_ip_address_blocked(ipaddress.ip_address("64:ff9b::a9fe:a9fe")) is True
    # 64:ff9b::225d:5055 embeds 34.93.80.85 (public Google Cloud / pmkisan) -> permitted
    assert is_ip_address_blocked(ipaddress.ip_address("64:ff9b::225d:5055")) is False

