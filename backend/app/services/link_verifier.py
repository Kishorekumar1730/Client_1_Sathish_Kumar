import datetime
import ipaddress
import socket
import time
import warnings
from typing import Any
from urllib.parse import urlparse

try:
    import requests
    try:
        requests.packages.urllib3.disable_warnings()
    except (AttributeError, ImportError):
        pass
except (ImportError, ModuleNotFoundError):
    requests = None

from sqlalchemy.orm import Session

from app.db.models import Scheme

warnings.filterwarnings("ignore", message=".*Unverified HTTPS request.*")

BROWSER_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
)

def is_safe_destination(url: str) -> tuple[bool, str]:
    """
    SSRF Protection: Validates that the URL does not resolve to private, loopback,
    link-local, cloud metadata, or prohibited internal network destinations.
    """
    if not url:
        return False, "Empty URL"
    try:
        parsed = urlparse(url)
        if parsed.scheme.lower() not in ("http", "https"):
            return False, f"Unsupported scheme: {parsed.scheme}"

        host = parsed.hostname
        if not host:
            return False, "Missing hostname in URL"

        # Reject obvious localhost / internal hostnames
        host_lower = host.lower()
        if host_lower in ("localhost", "127.0.0.1", "0.0.0.0", "::1", "metadata.google.internal") or host_lower.endswith((".local", ".internal", ".localhost")):
            return False, f"Prohibited hostname: {host}"

        try:
            addr_info = socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
        except socket.gaierror as e:
            return False, f"DNS resolution failed: {e}"

        for family, _, _, _, sockaddr in addr_info:
            ip_str = sockaddr[0]
            ip = ipaddress.ip_address(ip_str)

            # Allow well-known NAT64 translation prefix (RFC 6052: 64:ff9b::/96) by checking mapped IPv4
            if ip.version == 6 and ip in ipaddress.ip_network("64:ff9b::/96"):
                ipv4_int = int(ip) & 0xFFFFFFFF
                ip = ipaddress.IPv4Address(ipv4_int)

            if ip.is_loopback:
                return False, f"Loopback address rejected: {ip}"
            if ip.is_private:
                return False, f"Private network IP rejected: {ip}"
            if ip.is_link_local:
                return False, f"Link-local IP rejected: {ip}"
            if ip == ipaddress.ip_address("0.0.0.0") or ip == ipaddress.ip_address("::"):
                return False, f"Wildcard IP rejected: {ip}"
            if str(ip).startswith("169.254."):
                return False, f"Cloud metadata / link-local rejected: {ip}"

        return True, "Safe"
    except Exception as ex:
        return False, f"URL validation error: {ex!s}"


def probe_url(url: str, timeout: int = 15, max_retries: int = 1) -> dict[str, Any]:
    """
    Probe a single URL with:
    - SSRF prevention
    - HEAD request with fallback to GET
    - SSL tolerance for government certificates with ssl_warning reporting
    - Redirect chain analysis and redirect loop protection
    - Inconclusive classification for 403 / 429 / bot protection
    """
    if not url or not url.strip():
        return {
            "original_url": url,
            "final_url": None,
            "http_status": None,
            "status": "empty",
            "redirected": False,
            "ssl_warning": False,
            "error": "URL not provided",
            "latency_ms": 0
        }

    clean_url = url.strip()
    safe, reason = is_safe_destination(clean_url)
    if not safe:
        return {
            "original_url": clean_url,
            "final_url": None,
            "http_status": None,
            "status": "rejected",
            "redirected": False,
            "ssl_warning": False,
            "error": f"Security restriction: {reason}",
            "latency_ms": 0
        }

    headers = {"User-Agent": BROWSER_USER_AGENT, "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"}

    last_error = None
    ssl_warning = False

    if requests is None:
        try:
            import httpx
            start_time = time.time()
            with httpx.Client(follow_redirects=True, timeout=timeout, verify=False) as client:
                resp = client.get(clean_url, headers=headers)
                latency = int((time.time() - start_time) * 1000)
                final_url = str(resp.url)
                redirected = final_url.rstrip("/") != clean_url.rstrip("/")
                status = "verified" if 200 <= resp.status_code < 300 else "unverified"
                return {
                    "original_url": clean_url,
                    "final_url": final_url,
                    "http_status": resp.status_code,
                    "status": status,
                    "redirected": redirected,
                    "ssl_warning": False,
                    "error": None,
                    "latency_ms": latency
                }
        except Exception as e:
            return {
                "original_url": clean_url,
                "final_url": None,
                "http_status": None,
                "status": "unverified",
                "redirected": False,
                "ssl_warning": False,
                "error": str(e),
                "latency_ms": 0
            }

    for attempt in range(max_retries + 1):
        start_time = time.time()
        try:
            # First try with SSL verification enabled
            session = requests.Session()
            session.max_redirects = 8

            resp = None
            # Attempt HEAD first
            try:
                resp = session.head(clean_url, headers=headers, timeout=timeout, allow_redirects=True, verify=True)
                # Fallback to GET if HEAD returned anything other than 2xx (government servers frequently return 404 or 405 to HEAD)
                if resp.status_code < 200 or resp.status_code >= 300:
                    resp = session.get(clean_url, headers=headers, timeout=timeout, allow_redirects=True, stream=True, verify=True)
            except requests.exceptions.SSLError:
                # Many NIC / State government servers use custom CAs; test with verify=False to confirm accessibility
                ssl_warning = True
                resp = session.get(clean_url, headers=headers, timeout=timeout, allow_redirects=True, stream=True, verify=False)
            except (requests.exceptions.RequestException, Exception):
                # Fallback to GET if HEAD failed
                try:
                    resp = session.get(clean_url, headers=headers, timeout=timeout, allow_redirects=True, stream=True, verify=True)
                except requests.exceptions.SSLError:
                    ssl_warning = True
                    resp = session.get(clean_url, headers=headers, timeout=timeout, allow_redirects=True, stream=True, verify=False)

            latency = int((time.time() - start_time) * 1000)
            final_url = resp.url
            redirected = len(resp.history) > 0 or (final_url.rstrip("/") != clean_url.rstrip("/"))
            status_code = resp.status_code

            # Determine verified status according to strict rules
            if 200 <= status_code < 300:
                if redirected and urlparse(final_url).netloc != urlparse(clean_url).netloc:
                    status = "redirected"
                else:
                    status = "verified"
                return {
                    "original_url": clean_url,
                    "final_url": final_url,
                    "http_status": status_code,
                    "status": status,
                    "redirected": redirected,
                    "ssl_warning": ssl_warning,
                    "error": None,
                    "latency_ms": latency
                }
            elif status_code in (404, 410, 500, 502, 504):
                return {
                    "original_url": clean_url,
                    "final_url": final_url,
                    "http_status": status_code,
                    "status": "broken",
                    "redirected": redirected,
                    "ssl_warning": ssl_warning,
                    "error": f"HTTP {status_code} response",
                    "latency_ms": latency
                }
            elif status_code in (401, 403, 429):
                # Inconclusive (bot protection, WAF, or rate-limited)
                return {
                    "original_url": clean_url,
                    "final_url": final_url,
                    "http_status": status_code,
                    "status": "unverified",
                    "redirected": redirected,
                    "ssl_warning": ssl_warning,
                    "error": f"Inconclusive response: HTTP {status_code} (access restricted/WAF)",
                    "latency_ms": latency
                }
            else:
                return {
                    "original_url": clean_url,
                    "final_url": final_url,
                    "http_status": status_code,
                    "status": "unverified",
                    "redirected": redirected,
                    "ssl_warning": ssl_warning,
                    "error": f"HTTP status code {status_code}",
                    "latency_ms": latency
                }

        except requests.exceptions.SSLError:
            # Retry with verify=False
            ssl_warning = True
            try:
                resp = requests.get(clean_url, headers=headers, timeout=timeout, allow_redirects=True, stream=True, verify=False)
                latency = int((time.time() - start_time) * 1000)
                final_url = resp.url
                redirected = len(resp.history) > 0 or (final_url.rstrip("/") != clean_url.rstrip("/"))
                status = "verified" if 200 <= resp.status_code < 300 else "unverified"
                return {
                    "original_url": clean_url,
                    "final_url": final_url,
                    "http_status": resp.status_code,
                    "status": status,
                    "redirected": redirected,
                    "ssl_warning": True,
                    "error": "State/NIC SSL certificate not in default root store",
                    "latency_ms": latency
                }
            except Exception as e:
                last_error = f"SSL error: {e}"
        except (requests.exceptions.Timeout, requests.exceptions.ConnectTimeout, requests.exceptions.ReadTimeout) as t_err:
            last_error = f"Timeout after {timeout}s: {t_err}"
            time.sleep(1.0)
        except requests.exceptions.TooManyRedirects:
            return {
                "original_url": clean_url,
                "final_url": None,
                "http_status": None,
                "status": "broken",
                "redirected": True,
                "ssl_warning": ssl_warning,
                "error": "Redirect loop detected",
                "latency_ms": int((time.time() - start_time) * 1000)
            }
        except Exception as gen_err:
            last_error = f"{type(gen_err).__name__}: {gen_err}"
            time.sleep(1.0)

    return {
        "original_url": clean_url,
        "final_url": None,
        "http_status": None,
        "status": "broken",
        "redirected": False,
        "ssl_warning": ssl_warning,
        "error": last_error or "Probe failed after retries",
        "latency_ms": 0
    }


def verify_and_update_scheme(scheme: Scheme, db: Session) -> dict[str, Any]:
    """
    Verifies both information URL and application URL for a scheme,
    updates PostgreSQL record fields, and returns a detailed verification audit object.
    """
    now = datetime.datetime.now(datetime.UTC)

    # 1. Probe official information URL
    info_target = scheme.official_information_url or scheme.source_url or scheme.official_url
    info_res = probe_url(info_target, timeout=12)

    # 2. Probe application URL if present
    app_target = scheme.official_application_url
    app_res = probe_url(app_target, timeout=12) if app_target else None

    # Determine consolidated status and direct apply flag
    is_info_ok = info_res["status"] in ("verified", "redirected")
    is_app_ok = app_res is not None and app_res["status"] in ("verified", "redirected")

    verification_notes = []

    if info_res["error"]:
        verification_notes.append(f"Info portal note: {info_res['error']}")
    if info_res.get("ssl_warning"):
        verification_notes.append("Info portal uses government CA certificate")
    if info_res.get("redirected") and info_res.get("final_url"):
        verification_notes.append(f"Info portal redirected to: {info_res['final_url']}")

    if app_res:
        if app_res["error"]:
            verification_notes.append(f"Application portal note: {app_res['error']}")
        if app_res.get("ssl_warning"):
            verification_notes.append("App portal uses government CA certificate")
        if app_res.get("redirected") and app_res.get("final_url"):
            verification_notes.append(f"App portal redirected to: {app_res['final_url']}")
    else:
        verification_notes.append("Online application not offered; application via local district office or CSC.")

    final_redirect = None
    if app_res and app_res.get("final_url") and app_res.get("final_url") != app_target:
        final_redirect = app_res.get("final_url")
    elif info_res.get("final_url") and info_res.get("final_url") != info_target:
        final_redirect = info_res.get("final_url")

    # Publication rules:
    # Rule 1: Verified info + verified application -> verified & is_direct_apply = True
    # Rule 2: Verified info + no online application -> info_only & is_direct_apply = False
    # Rule 3: Verified info + broken/unverified app -> info_only & is_direct_apply = False (disabled for safety)
    # Rule 4: Broken info -> broken / needs_review
    if is_info_ok and is_app_ok:
        stored_status = "verified"
        scheme.is_direct_apply = True
        scheme.official_url = app_res.get("final_url") or app_target
    elif is_info_ok and not app_target:
        stored_status = "info_only"
        scheme.is_direct_apply = False
        scheme.official_url = info_res.get("final_url") or info_target
    elif is_info_ok and app_target and not is_app_ok:
        stored_status = "info_only"
        scheme.is_direct_apply = False # Safely disable broken/unverified application URL
        scheme.official_url = info_res.get("final_url") or info_target
        verification_notes.append("Application link safely disabled due to unverified portal accessibility.")
    elif info_res["status"] == "redirected":
        stored_status = "redirected"
        scheme.official_url = info_res.get("final_url") or info_target
    else:
        stored_status = "broken" if info_res["status"] == "broken" else "unverified"
        scheme.is_direct_apply = False

    scheme.link_status = stored_status
    scheme.last_checked_at = now
    scheme.final_redirect_url = final_redirect
    scheme.verification_notes = " | ".join(verification_notes) if verification_notes else "Verified official government source."
    if is_info_ok:
        scheme.last_verified_at = now

    db.commit()
    db.refresh(scheme)

    return {
        "id": scheme.id,
        "title": scheme.title,
        "type": scheme.type,
        "info_url": info_target,
        "info_res": info_res,
        "app_url": app_target,
        "app_res": app_res,
        "stored_status": stored_status,
        "is_direct_apply": scheme.is_direct_apply,
        "official_url": scheme.official_url,
        "final_redirect_url": scheme.final_redirect_url,
        "notes": scheme.verification_notes
    }


def verify_all_schemes_in_db(db: Session, delay_between_requests: float = 0.5) -> list[dict[str, Any]]:
    """
    Controlled batch verification of all scheme URLs stored in PostgreSQL.
    """
    schemes = db.query(Scheme).order_by(Scheme.id).all()
    results = []
    for s in schemes:
        res = verify_and_update_scheme(s, db)
        results.append(res)
        time.sleep(delay_between_requests)
    return results
