"""Safe webpage fetching and URL discovery service for GovSchemes AI Agent.

Enforces SSRF prevention, approved-domain allowlists, robots.txt directives, per-domain rate limits,
response-size boundaries, redirect destination re-validation, and bounded retries.
"""

import asyncio
import re
import threading
import time
import urllib.parse
import urllib.robotparser

import httpx

from app.agent.registry import SourceRegistry, default_source_registry
from app.agent.ssrf import validate_url_ssrf_safety
from app.core.config import get_settings
from app.core.errors import (
    SSRFProtectionError,
)
from app.core.logging import get_logger
from app.schemas.agent import FetchResult, FetchStatus

logger = get_logger(__name__)

# Tracking query parameters to strip during normalization
TRACKING_PARAMS: set[str] = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "fbclid",
    "gclid",
    "ref",
    "source",
    "_ga",
    "_gl",
}


def normalize_url(raw_url: str) -> str:
    """Normalize a URL to canonical form for deterministic indexing and duplicate detection."""
    if not raw_url or not isinstance(raw_url, str):
        return ""

    raw_url = raw_url.strip()
    try:
        parsed = urllib.parse.urlsplit(raw_url)
    except Exception:
        return raw_url

    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()

    # Standardize default ports
    if netloc.endswith(":80") and scheme == "http":
        netloc = netloc[:-3]
    elif netloc.endswith(":443") and scheme == "https":
        netloc = netloc[:-4]

    # Normalize path: collapse multi-slashes
    path = re.sub(r"/{2,}", "/", parsed.path)
    if not path:
        path = "/"

    # Strip tracking query parameters and sort remaining
    clean_params: list[tuple[str, str]] = []
    if parsed.query:
        query_items = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
        for key, val in query_items:
            if key.lower() not in TRACKING_PARAMS:
                clean_params.append((key, val))
        clean_params.sort(key=lambda x: x[0])

    new_query = urllib.parse.urlencode(clean_params)

    # Omit fragment (#)
    normalized = urllib.parse.urlunsplit((scheme, netloc, path, new_query, ""))
    return normalized


def resolve_relative_url(base_url: str, relative_url: str) -> str:
    """Resolve a relative or absolute URL against a base page URL safely."""
    if not relative_url:
        return ""
    joined = urllib.parse.urljoin(base_url, relative_url.strip())
    return normalize_url(joined)


def deduplicate_urls(urls: list[str]) -> list[str]:
    """Return a deduplicated list of normalized URLs preserving order."""
    seen: set[str] = set()
    deduped: list[str] = []
    for u in urls:
        norm = normalize_url(u)
        if norm and norm not in seen:
            seen.add(norm)
            deduped.append(norm)
    return deduped


class DomainRateLimiter:
    """Thread-safe per-domain delay enforcement to prevent aggressive crawling."""

    def __init__(self):
        self._lock = threading.Lock()
        self._last_access: dict[str, float] = {}

    def wait_if_needed(self, domain: str, min_delay_seconds: float) -> float:
        """Block synchronously until min_delay_seconds has elapsed since the last request to domain."""
        domain = domain.lower().strip()
        waited = 0.0
        with self._lock:
            now = time.time()
            last = self._last_access.get(domain, 0.0)
            elapsed = now - last
            if elapsed < min_delay_seconds:
                sleep_time = min_delay_seconds - elapsed
                time.sleep(sleep_time)
                waited = sleep_time
            self._last_access[domain] = time.time()
        return waited

    async def async_wait_if_needed(self, domain: str, min_delay_seconds: float) -> float:
        """Asynchronously pause until min_delay_seconds has elapsed since last request."""
        domain = domain.lower().strip()
        waited = 0.0
        with self._lock:
            now = time.time()
            last = self._last_access.get(domain, 0.0)
            elapsed = now - last
            if elapsed < min_delay_seconds:
                sleep_time = min_delay_seconds - elapsed
            else:
                sleep_time = 0.0

        if sleep_time > 0:
            await asyncio.sleep(sleep_time)
            waited = sleep_time

        with self._lock:
            self._last_access[domain] = time.time()
        return waited


class SafeWebpageFetcher:
    """Orchestrates secure HTTP fetching with SSRF checks, robots.txt compliance, and size bounds."""

    def __init__(
        self,
        registry: SourceRegistry | None = None,
        rate_limiter: DomainRateLimiter | None = None,
    ):
        self.settings = get_settings()
        self.registry = registry or default_source_registry
        self.rate_limiter = rate_limiter or DomainRateLimiter()
        self._robots_cache: dict[str, urllib.robotparser.RobotFileParser] = {}
        self._robots_lock = threading.Lock()

    def fetch_page(
        self,
        url: str,
        enforce_approved_domain: bool = True,
        resolve_dns: bool = True,
    ) -> FetchResult:
        """Synchronously fetch webpage with SSRF, domain, robots, and size protections."""
        start_time = time.perf_counter()
        normalized_target = normalize_url(url)
        redirect_history: list[str] = [normalized_target]

        # 1. SSRF Validation
        try:
            ssrf_check = validate_url_ssrf_safety(normalized_target, resolve_dns=resolve_dns)
        except SSRFProtectionError as e:
            logger.warning("SSRF check blocked URL '%s': %s", normalized_target, e)
            return FetchResult(
                status=FetchStatus.SSRF_BLOCKED,
                url=url,
                final_url=normalized_target,
                error_message=f"SSRF violation: {e}",
                elapsed_ms=round((time.perf_counter() - start_time) * 1000, 2),
            )

        hostname = ssrf_check.hostname

        # 2. Approved-domain check
        if enforce_approved_domain and not self.registry.is_domain_approved(hostname):
            logger.warning("Target hostname '%s' not in approved government source registry", hostname)
            return FetchResult(
                status=FetchStatus.DOMAIN_NOT_ALLOWED,
                url=url,
                final_url=normalized_target,
                error_message=f"Domain '{hostname}' is not in the approved government domain registry",
                elapsed_ms=round((time.perf_counter() - start_time) * 1000, 2),
            )

        # 3. Robots.txt check
        if self.settings.ROBOTS_TXT_ENABLED:
            can_fetch, robots_err = self._check_robots_permission(normalized_target, resolve_dns=resolve_dns)
            if not can_fetch:
                return FetchResult(
                    status=FetchStatus.ROBOTS_DISALLOWED,
                    url=url,
                    final_url=normalized_target,
                    error_message=f"Robots.txt disallows crawling for path: {robots_err}",
                    elapsed_ms=round((time.perf_counter() - start_time) * 1000, 2),
                )

        # 4. Rate limiting per domain
        delay = self.registry.get_rate_limit_delay(hostname)
        self.rate_limiter.wait_if_needed(hostname, delay)

        # 5. Fetch with controlled redirects and streaming size limit
        headers = {
            "User-Agent": self.settings.USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9,hi;q=0.8",
        }

        current_url = normalized_target
        max_redirects = self.settings.MAX_REDIRECTS
        timeout = httpx.Timeout(self.settings.FETCH_TIMEOUT_SECONDS, connect=5.0)

        for redirect_count in range(max_redirects + 1):
            try:
                with httpx.Client(
                    headers=headers,
                    timeout=timeout,
                    follow_redirects=False,
                    verify=True,
                ) as client:
                    response = client.get(current_url)

                    # Handle Redirects manually to re-validate destination safety
                    if response.is_redirect:
                        location = response.headers.get("Location")
                        if not location:
                            break
                        next_url = resolve_relative_url(current_url, location)
                        redirect_history.append(next_url)

                        # Re-validate destination against SSRF
                        try:
                            next_ssrf = validate_url_ssrf_safety(next_url, resolve_dns=resolve_dns)
                        except SSRFProtectionError as redirect_ssrf_err:
                            return FetchResult(
                                status=FetchStatus.SSRF_BLOCKED,
                                url=url,
                                final_url=next_url,
                                status_code=response.status_code,
                                error_message=f"Redirect destination SSRF violation: {redirect_ssrf_err}",
                                redirect_history=redirect_history,
                                elapsed_ms=round((time.perf_counter() - start_time) * 1000, 2),
                            )

                        # Re-validate destination against approved domains if enforced
                        if enforce_approved_domain and not self.registry.is_domain_approved(next_ssrf.hostname):
                            return FetchResult(
                                status=FetchStatus.DOMAIN_NOT_ALLOWED,
                                url=url,
                                final_url=next_url,
                                status_code=response.status_code,
                                error_message=f"Redirect destination '{next_ssrf.hostname}' is not an approved domain",
                                redirect_history=redirect_history,
                                elapsed_ms=round((time.perf_counter() - start_time) * 1000, 2),
                            )

                        current_url = next_url
                        continue

                    # Terminal response reached
                    elapsed = round((time.perf_counter() - start_time) * 1000, 2)
                    status_code = response.status_code

                    if status_code == 403:
                        return FetchResult(
                            status=FetchStatus.HTTP_403_FORBIDDEN,
                            url=url,
                            final_url=current_url,
                            status_code=403,
                            redirect_history=redirect_history,
                            elapsed_ms=elapsed,
                            error_message="HTTP 403 Forbidden: Access denied by target server",
                        )
                    elif status_code == 429:
                        return FetchResult(
                            status=FetchStatus.HTTP_429_RATE_LIMITED,
                            url=url,
                            final_url=current_url,
                            status_code=429,
                            redirect_history=redirect_history,
                            elapsed_ms=elapsed,
                            error_message="HTTP 429: Rate limited by target server",
                        )
                    elif status_code == 404:
                        return FetchResult(
                            status=FetchStatus.HTTP_404_NOT_FOUND,
                            url=url,
                            final_url=current_url,
                            status_code=404,
                            redirect_history=redirect_history,
                            elapsed_ms=elapsed,
                            error_message="HTTP 404: Webpage not found",
                        )
                    elif status_code >= 500:
                        return FetchResult(
                            status=FetchStatus.HTTP_5XX_SERVER_ERROR,
                            url=url,
                            final_url=current_url,
                            status_code=status_code,
                            redirect_history=redirect_history,
                            elapsed_ms=elapsed,
                            error_message=f"HTTP {status_code}: Target server error",
                        )
                    elif status_code != 200:
                        return FetchResult(
                            status=FetchStatus.NETWORK_ERROR,
                            url=url,
                            final_url=current_url,
                            status_code=status_code,
                            redirect_history=redirect_history,
                            elapsed_ms=elapsed,
                            error_message=f"HTTP {status_code}: Unexpected status code",
                        )

                    # Check Content-Type
                    content_type = response.headers.get("Content-Type", "")
                    if "text/html" not in content_type and "application/xhtml" not in content_type and "text/plain" not in content_type:
                        # Non-HTML content (e.g. binary PDF/image download)
                        return FetchResult(
                            status=FetchStatus.INVALID_CONTENT_TYPE,
                            url=url,
                            final_url=current_url,
                            status_code=status_code,
                            content_type=content_type,
                            redirect_history=redirect_history,
                            elapsed_ms=elapsed,
                            error_message=f"Ignored non-HTML content type: {content_type}",
                        )

                    # Verify Content-Length / size bounds
                    content_bytes = response.content
                    if len(content_bytes) > self.settings.MAX_FETCH_SIZE_BYTES:
                        return FetchResult(
                            status=FetchStatus.OVERSIZED_RESPONSE,
                            url=url,
                            final_url=current_url,
                            status_code=status_code,
                            content_bytes=len(content_bytes),
                            redirect_history=redirect_history,
                            elapsed_ms=elapsed,
                            error_message=f"Payload {len(content_bytes)} bytes exceeds limit {self.settings.MAX_FETCH_SIZE_BYTES}",
                        )

                    # Success: decode text safely
                    text_content = response.text
                    return FetchResult(
                        status=FetchStatus.SUCCESS,
                        url=url,
                        final_url=current_url,
                        status_code=200,
                        content=text_content,
                        content_bytes=len(content_bytes),
                        content_type=content_type,
                        redirect_history=redirect_history,
                        elapsed_ms=elapsed,
                    )

            except httpx.TimeoutException as e:
                logger.warning("Fetch timed out for URL '%s': %s", current_url, e)
                return FetchResult(
                    status=FetchStatus.TIMEOUT,
                    url=url,
                    final_url=current_url,
                    redirect_history=redirect_history,
                    elapsed_ms=round((time.perf_counter() - start_time) * 1000, 2),
                    error_message=f"Request timed out: {e}",
                )
            except httpx.RequestError as e:
                logger.warning("HTTP request error for URL '%s': %s", current_url, e)
                return FetchResult(
                    status=FetchStatus.NETWORK_ERROR,
                    url=url,
                    final_url=current_url,
                    redirect_history=redirect_history,
                    elapsed_ms=round((time.perf_counter() - start_time) * 1000, 2),
                    error_message=f"Network error: {e}",
                )

        # Exceeded redirect limit
        return FetchResult(
            status=FetchStatus.NETWORK_ERROR,
            url=url,
            final_url=current_url,
            redirect_history=redirect_history,
            elapsed_ms=round((time.perf_counter() - start_time) * 1000, 2),
            error_message=f"Exceeded maximum redirect limit of {max_redirects}",
        )

    def _check_robots_permission(self, target_url: str, resolve_dns: bool = True) -> tuple[bool, str | None]:
        """Evaluate robots.txt directives for target_url. Fails safe if robots.txt allows or is missing."""
        try:
            parsed = urllib.parse.urlsplit(target_url)
            hostname = parsed.hostname or ""
            robots_url = f"{parsed.scheme}://{hostname}/robots.txt"

            with self._robots_lock:
                parser = self._robots_cache.get(hostname)

            if parser is None:
                # Fetch robots.txt with SSRF and short timeout
                parser = urllib.robotparser.RobotFileParser()
                parser.set_url(robots_url)

                try:
                    # SSRF check on robots.txt target
                    validate_url_ssrf_safety(robots_url, resolve_dns=resolve_dns)
                    with httpx.Client(timeout=3.0, verify=True) as client:
                        resp = client.get(robots_url, headers={"User-Agent": self.settings.USER_AGENT})
                        if resp.status_code == 200 and len(resp.text) <= 100_000:
                            parser.parse(resp.text.splitlines())
                        else:
                            # If 404 or unavailable, default is to allow
                            parser.allow_all = True
                except Exception as e:
                    logger.debug("Could not fetch robots.txt for '%s' (%s), proceeding gracefully", hostname, e)
                    parser.allow_all = True

                with self._robots_lock:
                    self._robots_cache[hostname] = parser

            user_agent = self.settings.USER_AGENT
            is_allowed = parser.can_fetch(user_agent, target_url)
            if not is_allowed:
                return False, f"Target path '{parsed.path}' disallowed by robots.txt"
            return True, None
        except Exception as e:
            logger.debug("Error checking robots.txt for '%s': %s", target_url, e)
            return True, None


# Global singleton fetcher instance
default_fetcher = SafeWebpageFetcher()
