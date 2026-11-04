"""Outbound official link verification service for GovSchemes AI Agent.

Performs safe probes of candidate application and information URLs to verify link health,
detect broken endpoints, classify redirect chains, and categorize portal availability.
STRICTLY PROHIBITED: Modifying, deleting, or deactivating existing database records.
"""

import time

import httpx

from app.agent.fetcher import normalize_url, resolve_relative_url
from app.agent.ssrf import validate_url_ssrf_safety
from app.core.config import get_settings
from app.core.errors import SSRFProtectionError
from app.core.logging import get_logger
from app.schemas.agent import LinkStatusEnum, LinkVerificationResult

logger = get_logger(__name__)


class SafeLinkVerifier:
    """Probes URLs using HEAD/GET requests with SSRF guards and bounded timeouts."""

    def __init__(self, timeout_seconds: float = 5.0):
        self.timeout_seconds = timeout_seconds
        self.settings = get_settings()

    def verify_link(
        self,
        url: str | None,
        resolve_dns: bool = True,
        is_application_link: bool = False,
    ) -> LinkVerificationResult:
        """Probe an outbound URL and return its classified link verification status."""
        start_time = time.perf_counter()

        if not url or not isinstance(url, str) or not url.strip():
            return LinkVerificationResult(
                url="",
                link_status=LinkStatusEnum.UNVERIFIED,
                notes="No URL provided for verification.",
            )

        clean_url = normalize_url(url.strip())

        # 1. SSRF Safety Check
        try:
            validate_url_ssrf_safety(clean_url, resolve_dns=resolve_dns)
        except SSRFProtectionError as e:
            return LinkVerificationResult(
                url=url,
                link_status=LinkStatusEnum.ACCESS_DENIED,
                notes=f"SSRF violation blocked link verification: {e}",
                response_time_ms=round((time.perf_counter() - start_time) * 1000, 2),
            )

        headers = {
            "User-Agent": self.settings.USER_AGENT,
            "Accept": "*/*",
        }
        timeout = httpx.Timeout(self.timeout_seconds, connect=3.0)

        current_url = clean_url
        final_url = clean_url
        status_code = None
        was_redirected = False

        try:
            with httpx.Client(
                headers=headers,
                timeout=timeout,
                follow_redirects=False,
                verify=True,
            ) as client:
                for _ in range(4):  # Max 3 redirects
                    # Attempt HEAD first
                    try:
                        resp = client.head(current_url)
                        if resp.status_code == 405:  # Method Not Allowed
                            resp = client.get(current_url, headers={"Range": "bytes=0-1024"})
                    except Exception:
                        # Fall back to GET if HEAD failed
                        resp = client.get(current_url, headers={"Range": "bytes=0-1024"})

                    status_code = resp.status_code

                    if resp.is_redirect:
                        was_redirected = True
                        loc = resp.headers.get("Location")
                        if not loc:
                            break
                        next_url = resolve_relative_url(current_url, loc)
                        # Re-validate destination against SSRF
                        try:
                            validate_url_ssrf_safety(next_url, resolve_dns=resolve_dns)
                            current_url = next_url
                            final_url = next_url
                        except SSRFProtectionError as red_err:
                            return LinkVerificationResult(
                                url=url,
                                final_url=next_url,
                                link_status=LinkStatusEnum.ACCESS_DENIED,
                                http_status_code=status_code,
                                notes=f"Redirect destination blocked by SSRF check: {red_err}",
                                response_time_ms=round((time.perf_counter() - start_time) * 1000, 2),
                            )
                        continue

                    # Terminal response reached
                    final_url = current_url
                    break

            elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)

            if status_code is None:
                return LinkVerificationResult(
                    url=url,
                    link_status=LinkStatusEnum.TEMPORARILY_UNAVAILABLE,
                    notes="No HTTP response received from server.",
                    response_time_ms=elapsed_ms,
                )

            if status_code == 200:
                if was_redirected:
                    status = LinkStatusEnum.REDIRECTED
                    notes = f"Verified via redirect to {final_url}"
                elif not is_application_link and ("portal" in final_url or "home" in final_url or "index" in final_url):
                    status = LinkStatusEnum.INFORMATION_ONLY
                    notes = "Valid portal/information landing page."
                else:
                    status = LinkStatusEnum.VERIFIED
                    notes = "HTTP 200 OK: Link is reachable and active."

                return LinkVerificationResult(
                    url=url,
                    final_url=final_url,
                    link_status=status,
                    http_status_code=200,
                    response_time_ms=elapsed_ms,
                    notes=notes,
                )

            elif status_code in (401, 403):
                return LinkVerificationResult(
                    url=url,
                    final_url=final_url,
                    link_status=LinkStatusEnum.ACCESS_DENIED,
                    http_status_code=status_code,
                    response_time_ms=elapsed_ms,
                    notes=f"HTTP {status_code}: Access denied / authorization required.",
                )

            elif status_code == 429:
                return LinkVerificationResult(
                    url=url,
                    final_url=final_url,
                    link_status=LinkStatusEnum.RATE_LIMITED,
                    http_status_code=429,
                    response_time_ms=elapsed_ms,
                    notes="HTTP 429: Rate limited by server.",
                )

            elif status_code in (404, 410):
                return LinkVerificationResult(
                    url=url,
                    final_url=final_url,
                    link_status=LinkStatusEnum.BROKEN,
                    http_status_code=status_code,
                    response_time_ms=elapsed_ms,
                    notes=f"HTTP {status_code}: Resource not found or removed.",
                )

            elif status_code >= 500:
                return LinkVerificationResult(
                    url=url,
                    final_url=final_url,
                    link_status=LinkStatusEnum.TEMPORARILY_UNAVAILABLE,
                    http_status_code=status_code,
                    response_time_ms=elapsed_ms,
                    notes=f"HTTP {status_code}: Server temporarily unavailable.",
                )

            else:
                return LinkVerificationResult(
                    url=url,
                    final_url=final_url,
                    link_status=LinkStatusEnum.UNVERIFIED,
                    http_status_code=status_code,
                    response_time_ms=elapsed_ms,
                    notes=f"Unexpected HTTP status {status_code}.",
                )

        except httpx.TimeoutException as e:
            return LinkVerificationResult(
                url=url,
                link_status=LinkStatusEnum.TEMPORARILY_UNAVAILABLE,
                response_time_ms=round((time.perf_counter() - start_time) * 1000, 2),
                notes=f"Request timed out after {self.timeout_seconds}s: {e}",
            )
        except Exception as e:
            return LinkVerificationResult(
                url=url,
                link_status=LinkStatusEnum.TEMPORARILY_UNAVAILABLE,
                response_time_ms=round((time.perf_counter() - start_time) * 1000, 2),
                notes=f"Connection failure: {e}",
            )


# Global singleton verifier instance
default_link_verifier = SafeLinkVerifier()
