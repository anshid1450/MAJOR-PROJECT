import ipaddress
import socket
from urllib.parse import urlparse
from typing import Tuple, List, Optional
from backend.app.core.config import settings

class TargetSafetyError(Exception):
    """Raised when a target URL violates safety policies (SSRF, invalid scheme, credentials, etc.)"""
    pass

class WebsiteNotFoundError(TargetSafetyError):
    """Raised when target domain does not exist, has no DNS records, or is not an active website."""
    pass

def normalize_and_validate_url(raw_url: str) -> Tuple[str, str, int]:
    """
    Validates and normalizes target URL.
    Returns (normalized_url, hostname, port).
    Rejects:
    - Non http/https schemes
    - Embedded credentials (user:pass@host)
    - Non-standard ports (unless explicitly standard 80/443/8080/8443)
    - Empty or malformed hostnames
    """
    clean_url = raw_url.strip()
    if not clean_url.startswith(("http://", "https://")):
        # Prepend https if user omitted scheme
        clean_url = "https://" + clean_url

    parsed = urlparse(clean_url)
    
    if parsed.scheme not in ("http", "https"):
        raise TargetSafetyError(f"Prohibited URL scheme '{parsed.scheme}'. Only HTTP and HTTPS are permitted.")

    if parsed.username or parsed.password:
        raise TargetSafetyError("URLs with embedded credentials (username/password) are prohibited for security.")

    hostname = parsed.hostname
    if not hostname:
        raise TargetSafetyError("Invalid or missing hostname in URL.")

    # Check hostname length & format
    if len(hostname) > 253 or " " in hostname:
        raise TargetSafetyError("Invalid hostname format.")

    port = parsed.port
    if port is None:
        port = 443 if parsed.scheme == "https" else 80
    # Approved web ports: standard web ports + common local testbed/API ports
    approved_web_ports = (80, 443, 3000, 5000, 8000, 8080, 8443, 8888, 9000)
    if port not in approved_web_ports:
        raise TargetSafetyError(f"Port {port} is not in the list of approved web assessment ports ({', '.join(str(p) for p in approved_web_ports)}).")

    # Construct clean normalized URL, preserving path and query for targeted vulnerability assessment
    clean_path = parsed.path if parsed.path else "/"
    normalized_url = f"{parsed.scheme}://{hostname}"
    if (parsed.scheme == "https" and port != 443) or (parsed.scheme == "http" and port != 80):
        normalized_url += f":{port}"
    normalized_url += clean_path
    if parsed.query:
        normalized_url += f"?{parsed.query}"

    return normalized_url, hostname.lower(), port


def is_ip_prohibited(ip_str: str, allow_local: bool = False) -> bool:
    """
    Validates whether an IP address belongs to private, loopback, link-local, multicast,
    reserved, or cloud metadata ranges.
    Returns True if prohibited (unsafe for outbound scans), False if public/safe.
    Cloud metadata (169.254.169.254) is UNCONDITIONALLY prohibited.
    """
    try:
        ip = ipaddress.ip_address(ip_str)
    except ValueError:
        return True

    # Cloud metadata IP is unconditionally blocked
    if str(ip) == "169.254.169.254":
        return True

    # If local scope is explicitly authorized or allowed globally, allow private and loopback
    if allow_local or settings.ALLOW_LOCAL_TARGETS:
        return False

    # Check NAT64 Well-Known Prefix (64:ff9b::/96, RFC 6052) and Local Prefix (64:ff9b:1::/48)
    if ip.version == 6:
        try:
            if ip in ipaddress.IPv6Network("64:ff9b::/96") or ip in ipaddress.IPv6Network("64:ff9b:1::/48"):
                embedded_v4 = ipaddress.IPv4Address(ip.packed[-4:])
                return is_ip_prohibited(str(embedded_v4), allow_local=allow_local)
        except Exception:
            pass

    if (
        ip.is_loopback
        or ip.is_private
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    ):
        return True

    # IPv6 checks
    if ip.version == 6:
        if ip in ipaddress.IPv6Network("fc00::/7"):
            return True
        if ip.ipv4_mapped and is_ip_prohibited(str(ip.ipv4_mapped), allow_local=allow_local):
            return True

    return False


import time
import asyncio

_DNS_CACHE: dict = {}
_DNS_CACHE_TTL: float = 300.0  # 5 minutes cache

def resolve_and_verify_hostname(hostname: str, allow_local: bool = False) -> List[str]:
    """
    Resolves hostname to IP addresses and checks every IP against SSRF / prohibited list.
    Returns list of verified public IP addresses. Uses fast TTL cache to avoid redundant network lookups.
    """
    now = time.time()
    clean_host = hostname.strip().lower()

    if clean_host in _DNS_CACHE:
        cached_time, cached_ips = _DNS_CACHE[clean_host]
        if now - cached_time < _DNS_CACHE_TTL:
            return cached_ips

    try:
        addr_info = socket.getaddrinfo(clean_host, None, socket.AF_UNSPEC, socket.SOCK_STREAM)
    except socket.gaierror as e:
        raise TargetSafetyError(f"Could not resolve hostname '{hostname}': {str(e)}")

    resolved_ips = []
    for family, _, _, _, sockaddr in addr_info:
        ip_addr = sockaddr[0]
        if ip_addr not in resolved_ips:
            resolved_ips.append(ip_addr)

    if not resolved_ips:
        raise TargetSafetyError(f"No IP addresses resolved for hostname '{hostname}'.")

    # Validate each resolved IP
    prohibited_found = []
    for ip in resolved_ips:
        if is_ip_prohibited(ip, allow_local=allow_local):
            prohibited_found.append(ip)

    if prohibited_found:
        raise TargetSafetyError(
            f"Target resolved to restricted/private IP address ({', '.join(prohibited_found)}). "
            f"SSRF defense guardrails blocked this scan. To assess local testbeds, enable explicit local scope authorization."
        )

    _DNS_CACHE[clean_host] = (now, resolved_ips)
    return resolved_ips


async def async_resolve_and_verify_hostname(hostname: str, allow_local: bool = False) -> List[str]:
    """Non-blocking asynchronous wrapper around resolve_and_verify_hostname."""
    return await asyncio.to_thread(resolve_and_verify_hostname, hostname, allow_local)


KNOWN_PARKING_DOMAINS = (
    "hugedomains.com", "godaddy.com", "sedo.com", "dan.com",
    "afternic.com", "bodis.com", "parkingcrew.net", "domainmarket.com",
    "namecheap.com", "buydomains.com", "parklogic.com"
)

PARKING_KEYWORDS = (
    "buy this domain", "domain is for sale", "this domain is parked",
    "domain parked by", "hugedomains", "domain has expired",
    "is parked free", "inquire about this domain"
)


async def async_verify_website_active(
    target_url: str,
    hostname: str,
    port: int,
    allow_local: bool = False
) -> Tuple[bool, str, str]:
    """
    Verifies that the target domain exists in DNS, adheres to SSRF safety boundaries,
    and is hosting an active, reachable website (not NXDOMAIN, dead host, or parked placeholder).
    Returns (True, message, resolved_ip).
    Raises WebsiteNotFoundError or TargetSafetyError on failure.
    """
    clean_host = hostname.strip().lower()

    # 1. Hostname format validation
    if not allow_local and not settings.ALLOW_LOCAL_TARGETS:
        if clean_host in ("localhost", "127.0.0.1", "::1"):
            raise TargetSafetyError("Localhost is blocked by default SSRF safety guardrails.")
        if "." not in clean_host:
            raise WebsiteNotFoundError(f"No website found with name '{clean_host}'. A valid domain must include an extension like .com or .org.")
        parts = clean_host.split(".")
        tld = parts[-1]
        is_ip = False
        try:
            ipaddress.ip_address(clean_host)
            is_ip = True
        except ValueError:
            pass
        if not is_ip and (len(tld) < 2 or not tld.isalpha()):
            raise WebsiteNotFoundError(f"No website found with name '{clean_host}'. Invalid domain extension.")

    # 2. DNS Resolution & SSRF Boundary Check
    try:
        addr_info = await asyncio.to_thread(
            socket.getaddrinfo, clean_host, port, socket.AF_UNSPEC, socket.SOCK_STREAM
        )
    except (socket.gaierror, socket.herror) as e:
        raise WebsiteNotFoundError(f"No website found with name '{clean_host}'. The domain does not exist in DNS.")
    except Exception as e:
        raise WebsiteNotFoundError(f"No website found with name '{clean_host}': {str(e)}")

    if not addr_info:
        raise WebsiteNotFoundError(f"No website found with name '{clean_host}'. No IP addresses resolved.")

    resolved_ips = []
    for family, _, _, _, sockaddr in addr_info:
        ip_addr = sockaddr[0]
        if ip_addr not in resolved_ips:
            resolved_ips.append(ip_addr)

    for ip in resolved_ips:
        if is_ip_prohibited(ip, allow_local=allow_local):
            raise TargetSafetyError(
                f"Target resolved to restricted/private IP address ({ip}). "
                f"SSRF defense guardrails blocked this scan."
            )

    primary_ip = resolved_ips[0]

    # 3. HTTP / HTTPS Active Service Reachability Probe
    import httpx
    parsed = urlparse(target_url)
    primary_scheme = parsed.scheme if parsed.scheme in ("http", "https") else "https"
    schemes_to_probe = [primary_scheme]
    secondary_scheme = "http" if primary_scheme == "https" else "https"
    schemes_to_probe.append(secondary_scheme)

    reachable = False
    final_resp = None

    for scheme in schemes_to_probe:
        probe_port = port if (scheme == parsed.scheme) else (443 if scheme == "https" else 80)
        probe_url = f"{scheme}://{clean_host}"
        if (scheme == "https" and probe_port != 443) or (scheme == "http" and probe_port != 80):
            probe_url += f":{probe_port}"
        probe_url += "/"

        try:
            async with httpx.AsyncClient(
                verify=False,
                follow_redirects=True,
                timeout=httpx.Timeout(connect=3.5, read=4.0, write=4.0, pool=3.0)
            ) as client:
                resp = await client.get(
                    probe_url,
                    headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
                )
                reachable = True
                final_resp = resp
                break
        except (httpx.ConnectError, httpx.ConnectTimeout, httpx.NetworkError):
            continue
        except Exception:
            continue

    if not reachable or final_resp is None:
        raise WebsiteNotFoundError(
            f"No website found with name '{clean_host}'. The server is not reachable or is not hosting a website."
        )

    # 4. Parked Domain & Placeholder Redirect Detection
    final_url_str = str(final_resp.url).lower()
    for park in KNOWN_PARKING_DOMAINS:
        if park in final_url_str and park not in clean_host:
            raise WebsiteNotFoundError(
                f"No website found with name '{clean_host}'. The domain is parked or inactive ({park})."
            )

    body_lower = final_resp.text[:4000].lower() if final_resp.text else ""
    if any(kw in body_lower for kw in PARKING_KEYWORDS) and any(park in body_lower or park in final_url_str for park in KNOWN_PARKING_DOMAINS):
        raise WebsiteNotFoundError(
            f"No website found with name '{clean_host}'. The domain is parked with no active website."
        )

    return True, "Website verified and reachable", primary_ip



