"""SSRF (Server-Side Request Forgery) protection and URL validation utilities.

Protects against SSRF vulnerabilities by validating URL schemes, rejecting private,
loopback, link-local, carrier-grade NAT, testnet, and cloud provider metadata addresses.
"""

import ipaddress
import socket
import urllib.parse
from dataclasses import dataclass, field

from app.core.errors import SSRFProtectionError
from app.core.logging import get_logger

logger = get_logger(__name__)

# Known cloud provider metadata hostnames
CLOUD_METADATA_HOSTS: set[str] = {
    "169.254.169.254",
    "metadata.google.internal",
    "metadata",
    "instance-data",
    "metadata.azure.internal",
    "169.254.170.2",   # AWS ECS task metadata
    "100.100.100.200",  # Alibaba Cloud metadata
}

# Blocked IP networks
BLOCKED_NETWORKS = [
    ipaddress.ip_network("0.0.0.0/8"),          # Current network (only valid as source)
    ipaddress.ip_network("10.0.0.0/8"),          # RFC 1918 Private
    ipaddress.ip_network("100.64.0.0/10"),       # RFC 6598 Shared Address Space (CGNAT)
    ipaddress.ip_network("127.0.0.0/8"),        # RFC 1122 Loopback
    ipaddress.ip_network("169.254.0.0/16"),      # RFC 3927 Link-Local / Cloud Metadata
    ipaddress.ip_network("172.16.0.0/12"),       # RFC 1918 Private
    ipaddress.ip_network("192.0.0.0/24"),        # RFC 6890 IETF Protocol Assignments
    ipaddress.ip_network("192.0.2.0/24"),        # RFC 5737 Documentation (TEST-NET-1)
    ipaddress.ip_network("192.88.99.0/24"),      # RFC 3068 6to4 Relay Anycast
    ipaddress.ip_network("192.168.0.0/16"),      # RFC 1918 Private
    ipaddress.ip_network("198.18.0.0/15"),       # RFC 2544 Benchmarking
    ipaddress.ip_network("198.51.100.0/24"),     # RFC 5737 Documentation (TEST-NET-2)
    ipaddress.ip_network("203.0.113.0/24"),      # RFC 5737 Documentation (TEST-NET-3)
    ipaddress.ip_network("224.0.0.0/4"),        # RFC 5771 Multicast
    ipaddress.ip_network("240.0.0.0/4"),        # RFC 1112 Reserved / Class E
    ipaddress.ip_network("255.255.255.255/32"), # RFC 919 Limited Broadcast
    # IPv6 Networks
    ipaddress.ip_network("::/128"),             # Unspecified
    ipaddress.ip_network("::1/128"),            # Loopback
    ipaddress.ip_network("fc00::/7"),           # Unique Local Address (ULA)
    ipaddress.ip_network("fe80::/10"),          # Link-Local
    ipaddress.ip_network("ff00::/8"),           # Multicast
    ipaddress.ip_network("2001:db8::/32"),      # Documentation
]


@dataclass
class SafeUrlValidationResult:
    """Outcome of SSRF and URL safety verification."""

    is_safe: bool
    url: str
    hostname: str
    resolved_ips: list[str] = field(default_factory=list)
    reason: str | None = None


# Well-known NAT64 Prefix (RFC 6052)
NAT64_WELL_KNOWN_PREFIX = ipaddress.ip_network("64:ff9b::/96")


def is_ip_address_blocked(ip_addr: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    """Check if an IP address belongs to any blocked/private/reserved range."""
    # Special handling for RFC 6052 NAT64 Well-Known Prefix (64:ff9b::/96)
    # DNS64 synthesizes IPv6 addresses for IPv4 endpoints. Verify the embedded IPv4 address.
    if isinstance(ip_addr, ipaddress.IPv6Address) and ip_addr in NAT64_WELL_KNOWN_PREFIX:
        embedded_ipv4 = ipaddress.IPv4Address(int(ip_addr) & 0xFFFFFFFF)
        return is_ip_address_blocked(embedded_ipv4)

    # Check standard attributes
    if (
        ip_addr.is_private
        or ip_addr.is_loopback
        or ip_addr.is_link_local
        or ip_addr.is_multicast
        or ip_addr.is_reserved
        or ip_addr.is_unspecified
    ):
        return True

    # Check explicit network definitions
    for net in BLOCKED_NETWORKS:
        if ip_addr in net:
            return True

    return False


def resolve_hostname_ips(hostname: str) -> list[str]:
    """Resolve a hostname to IPv4 and IPv6 addresses."""
    try:
        # socket.getaddrinfo returns list of (family, type, proto, canonname, sockaddr)
        addr_infos = socket.getaddrinfo(hostname, None, proto=socket.IPPROTO_TCP)
        ips = list({info[4][0] for info in addr_infos})
        return ips
    except socket.gaierror as e:
        logger.warning("DNS resolution failed for hostname '%s': %s", hostname, e)
        return []


def validate_url_ssrf_safety(url: str, resolve_dns: bool = True) -> SafeUrlValidationResult:
    """Validate a URL against SSRF and non-routable targets.

    Raises SSRFProtectionError if the URL violates safety policies.
    """
    if not url or not isinstance(url, str):
        raise SSRFProtectionError("Empty or non-string URL provided")

    url = url.strip()

    try:
        parsed = urllib.parse.urlsplit(url)
    except Exception as e:
        raise SSRFProtectionError(f"Malformed URL structure: {e}")

    # Enforce safe HTTP / HTTPS scheme
    if parsed.scheme.lower() not in ("http", "https"):
        raise SSRFProtectionError(
            f"Prohibited URL scheme '{parsed.scheme}'. Only 'http' and 'https' are allowed."
        )

    hostname = (parsed.hostname or "").lower().strip()
    if not hostname:
        raise SSRFProtectionError("URL is missing a valid hostname")

    # Reject cloud metadata hostnames directly
    if hostname in CLOUD_METADATA_HOSTS or hostname.endswith(".internal"):
        raise SSRFProtectionError(f"Targeting cloud metadata or internal host '{hostname}' is blocked")

    # Check if the hostname is a direct IP literal
    try:
        ip = ipaddress.ip_address(hostname)
        if is_ip_address_blocked(ip):
            raise SSRFProtectionError(f"Target IP '{ip}' is private, loopback, or reserved")
        return SafeUrlValidationResult(
            is_safe=True,
            url=url,
            hostname=hostname,
            resolved_ips=[str(ip)],
        )
    except ValueError:
        # Not a raw IP literal; proceed to DNS resolution if requested
        pass

    resolved_ips: list[str] = []
    if resolve_dns:
        resolved_ips = resolve_hostname_ips(hostname)
        if not resolved_ips:
            # DNS failure
            raise SSRFProtectionError(f"Could not resolve hostname '{hostname}' via DNS")

        for ip_str in resolved_ips:
            try:
                ip_obj = ipaddress.ip_address(ip_str)
                if is_ip_address_blocked(ip_obj):
                    raise SSRFProtectionError(
                        f"Hostname '{hostname}' resolves to blocked/private IP '{ip_str}'"
                    )
            except ValueError:
                raise SSRFProtectionError(f"Invalid resolved IP '{ip_str}' for hostname '{hostname}'")

    return SafeUrlValidationResult(
        is_safe=True,
        url=url,
        hostname=hostname,
        resolved_ips=resolved_ips,
    )
