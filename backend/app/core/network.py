import time
import asyncio
import httpx
from urllib.parse import urlparse
from typing import Optional, Dict, Any, List, Tuple
from backend.app.core.config import settings
from backend.app.core.safety import (
    is_ip_prohibited,
    resolve_and_verify_hostname,
    async_resolve_and_verify_hostname,
    TargetSafetyError
)

USER_AGENT = "CyberSentinel-AI-Auditor/1.0 (+https://github.com/cybersentinel-ai/audit-bot; Educational Security Project)"

class SafeHttpResponse:
    def __init__(self, status_code: int, headers: Dict[str, str], text: str, latency_ms: float, final_url: str):
        self.status_code = status_code
        self.headers = headers
        self.text = text
        self.latency_ms = latency_ms
        self.final_url = final_url
        self.redirect_chain: List[str] = []

    def clone(self) -> "SafeHttpResponse":
        """Returns an independent shallow copy for thread-safe concurrent inspection."""
        cp = SafeHttpResponse(
            status_code=self.status_code,
            headers=dict(self.headers),
            text=self.text,
            latency_ms=self.latency_ms,
            final_url=self.final_url
        )
        cp.redirect_chain = list(self.redirect_chain)
        return cp

# High-performance in-memory response cache to eliminate redundant roundtrips across concurrent checks
_RESPONSE_CACHE: Dict[str, Tuple[float, SafeHttpResponse]] = {}
_RESPONSE_CACHE_TTL = 60.0  # 60s per audit target

# Persistent HTTP client connection pool with keepalive
_SHARED_CLIENT: Optional[httpx.AsyncClient] = None
_CLIENT_LOCK = asyncio.Lock()

async def get_shared_client() -> httpx.AsyncClient:
    """Returns a shared, keep-alive pooled AsyncClient for maximum throughput."""
    global _SHARED_CLIENT
    if _SHARED_CLIENT is None or _SHARED_CLIENT.is_closed:
        async with _CLIENT_LOCK:
            if _SHARED_CLIENT is None or _SHARED_CLIENT.is_closed:
                limits = httpx.Limits(max_keepalive_connections=20, max_connections=50, keepalive_expiry=30.0)
                transport = httpx.AsyncHTTPTransport(verify=False, limits=limits, retries=1)
                _SHARED_CLIENT = httpx.AsyncClient(
                    transport=transport,
                    verify=False,
                    follow_redirects=False,
                    timeout=httpx.Timeout(connect=3.5, read=5.0, write=5.0, pool=5.0)
                )
    return _SHARED_CLIENT


async def safe_fetch(
    url: str,
    method: str = "GET",
    params: Optional[Dict[str, Any]] = None,
    headers: Optional[Dict[str, str]] = None,
    data: Optional[Any] = None,
    json_data: Optional[Any] = None,
    follow_redirects: bool = False,
    timeout: Optional[float] = None,
    allow_local: bool = False
) -> SafeHttpResponse:
    """
    Performs safe HTTP request verifying host IP before connection and on every redirect hop.
    Features:
    - High-speed response caching for identical GET requests without parameters
    - Reused connection pool to minimize TLS handshake overhead
    - Bounded response body sizes and strict timeouts
    - Parameter, form data, and JSON payload support for active test probes
    """
    method_upper = method.upper()
    cache_key = f"{method_upper}:{url}:{follow_redirects}"
    now = time.time()

    # Fast cache lookup for standard baseline GET requests without custom parameters or headers
    if method_upper == "GET" and not headers and not params and not data and not json_data:
        if cache_key in _RESPONSE_CACHE:
            cached_time, cached_resp = _RESPONSE_CACHE[cache_key]
            if now - cached_time < _RESPONSE_CACHE_TTL:
                return cached_resp.clone()

    req_timeout = timeout or settings.DEFAULT_TIMEOUT_SECONDS
    parsed = urlparse(url)
    hostname = parsed.hostname
    if not hostname:
        raise TargetSafetyError(f"Invalid URL host: {url}")

    # Non-blocking async DNS and SSRF safety verification
    await async_resolve_and_verify_hostname(hostname, allow_local=allow_local)

    req_headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }
    if headers:
        req_headers.update(headers)

    redirect_chain = [url]
    current_url = url
    hops = 0

    client = await get_shared_client()
    timeout_config = httpx.Timeout(connect=min(3.5, req_timeout), read=req_timeout, write=req_timeout, pool=3.0)

    while True:
        start_t = time.perf_counter()
        request_kwargs: Dict[str, Any] = {
            "method": method,
            "url": current_url,
            "headers": req_headers,
            "follow_redirects": False,
            "timeout": timeout_config
        }
        if params:
            request_kwargs["params"] = params
        if data:
            request_kwargs["data"] = data
        if json_data is not None:
            request_kwargs["json"] = json_data

        resp = await client.request(**request_kwargs)
        elapsed_ms = round((time.perf_counter() - start_t) * 1000, 2)

        # Check status and manual redirect validation if requested
        if follow_redirects and resp.is_redirect and "location" in resp.headers:
            hops += 1
            if hops > settings.MAX_REDIRECT_HOPS:
                break

            next_url = str(resp.next_request.url if resp.next_request else resp.headers["location"])
            next_parsed = urlparse(next_url)
            next_host = next_parsed.hostname or hostname

            # Non-blocking async validation of next hop host
            await async_resolve_and_verify_hostname(next_host, allow_local=allow_local)
            redirect_chain.append(next_url)
            current_url = next_url
            continue

        # Read bounded body (max 2 MB)
        content = await resp.aread()
        if len(content) > settings.MAX_RESPONSE_SIZE_BYTES:
            content = content[:settings.MAX_RESPONSE_SIZE_BYTES]
        
        text_body = ""
        try:
            text_body = content.decode("utf-8", errors="replace")
        except Exception:
            pass

        response_headers = {k.lower(): v for k, v in resp.headers.items()}
        result = SafeHttpResponse(
            status_code=resp.status_code,
            headers=response_headers,
            text=text_body,
            latency_ms=elapsed_ms,
            final_url=str(resp.url)
        )
        result.redirect_chain = redirect_chain

        # Populate cache for GET queries without custom parameters
        if method_upper == "GET" and not headers and not params and not data and not json_data:
            _RESPONSE_CACHE[cache_key] = (now, result.clone())

        return result

