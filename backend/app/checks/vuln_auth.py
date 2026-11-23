import re
import urllib.parse
from typing import Dict, Any, List, Tuple, Optional
from backend.app.core.network import safe_fetch

AUTH_ENDPOINTS = [
    "/login",
    "/api/login",
    "/api/v1/auth/login",
    "/signin",
    "/auth",
    "/admin",
    "/user/login"
]

RATE_LIMIT_HEADERS = [
    "ratelimit-limit",
    "ratelimit-remaining",
    "ratelimit-reset",
    "x-ratelimit-limit",
    "x-ratelimit-remaining",
    "x-ratelimit-reset",
    "retry-after"
]

async def run_check_auth_protection(
    target_url: str,
    hostname: str,
    port: int,
    context: Optional[Dict[str, Any]] = None
) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """
    Vulnerability Check: Authentication & Brute-Force Protection Assessment
    CWE-307 | CWE-799 | OWASP Top 10 A07:2021-Identification and Authentication Failures

    Safety & Methodology:
    1. Discovers supported login and authentication endpoints.
    2. Inspects HTTP response headers for defensive rate limiting indicators.
    3. If active checks are explicitly authorized, sends a strictly bounded test sequence
       (max 3 attempts using dedicated dummy test credentials) to verify rate limiting / lockout.
    4. If active testing is not authorized, provides passive defensive posture assessment.
    5. Never performs credential stuffing, password spraying, or unrestricted guessing.
    """
    findings: List[Dict[str, Any]] = []
    evidence: Dict[str, Any] = {}
    status = "passed"
    allow_local = bool(context and context.get("allow_local"))
    active_approved = bool(context and context.get("active_tests_approved"))

    parsed = urllib.parse.urlparse(target_url)
    origin = f"{parsed.scheme}://{parsed.netloc}"

    discovered_auth_endpoint: Optional[str] = None
    endpoint_status_code = None
    observed_rate_headers: Dict[str, str] = {}
    captcha_detected = False

    try:
        # 1. Discover potential authentication endpoint
        # First check if the target URL itself appears to be a login route
        if any(term in parsed.path.lower() for term in ["login", "signin", "auth"]):
            discovered_auth_endpoint = target_url
        else:
            for path in AUTH_ENDPOINTS:
                test_url = f"{origin}{path}"
                resp = await safe_fetch(test_url, method="GET", timeout=4.0, allow_local=allow_local)
                if resp.status_code in (200, 401, 403, 302, 301):
                    discovered_auth_endpoint = test_url
                    endpoint_status_code = resp.status_code
                    # Inspect for captcha indicators
                    body_lower = resp.text.lower()
                    if any(term in body_lower for term in ["recaptcha", "hcaptcha", "turnstile", "cf-turnstile", "captcha"]):
                        captcha_detected = True
                    # Check for rate limit headers
                    for hdr in RATE_LIMIT_HEADERS:
                        if hdr in resp.headers:
                            observed_rate_headers[hdr] = resp.headers[hdr]
                    break

        if not discovered_auth_endpoint:
            evidence["auth_endpoint_detected"] = False
            evidence["note"] = "No standard public authentication endpoint detected on default paths."
            return "passed", evidence, findings

        evidence["auth_endpoint_detected"] = True
        evidence["endpoint"] = discovered_auth_endpoint
        evidence["captcha_protection_present"] = captcha_detected
        evidence["rate_limit_headers"] = observed_rate_headers
        evidence["active_testing_authorized"] = active_approved

        # 2. Active bounded rate-limiting evaluation (only if authorized)
        rate_limiting_triggered = False
        consecutive_failures_tested = 0

        if active_approved:
            # Send exactly 3 safe, benign failed login requests using fake non-existent account
            test_payload = {
                "username": "cs_probe_test_nonexistent_user",
                "password": "cs_test_probe_dummy_pw_93817",
                "email": "cs_probe_test_nonexistent@example.com"
            }

            for attempt in range(3):
                consecutive_failures_tested += 1
                probe_resp = await safe_fetch(
                    discovered_auth_endpoint,
                    method="POST",
                    json_data=test_payload,
                    timeout=5.0,
                    allow_local=allow_local
                )

                # Check if HTTP 429 Too Many Requests or lockout headers are observed
                if probe_resp.status_code == 429:
                    rate_limiting_triggered = True
                    break
                for hdr in RATE_LIMIT_HEADERS:
                    if hdr in probe_resp.headers:
                        observed_rate_headers[hdr] = probe_resp.headers[hdr]

            evidence["active_probes_sent"] = consecutive_failures_tested
            evidence["rate_limit_triggered"] = rate_limiting_triggered

        # 3. Evaluate results & generate findings
        if not observed_rate_headers and not rate_limiting_triggered and not captcha_detected:
            if active_approved:
                status = "warning"
                findings.append({
                    "check_id": "CHK_VULN_AUTH",
                    "title": "Absence of Observed Rate Limiting on Authentication Endpoint",
                    "description": (
                        f"Authentication endpoint '{discovered_auth_endpoint}' does not advertise standard "
                        f"RateLimit-* response headers, and repeated invalid attempts did not return HTTP 429 "
                        f"or lockout throttling within the test budget."
                    ),
                    "severity": "medium",
                    "confidence": "probable",
                    "impact": (
                        "Without progressive throttling or account lockout, attackers can mount online brute-force "
                        "and dictionary attacks against weak user passwords."
                    ),
                    "likelihood": "medium",
                    "affected_component": f"Authentication Service ({discovered_auth_endpoint})",
                    "remediation": (
                        "Implement IP-level and account-level rate limiting (e.g. slowapi in Python/FastAPI, express-rate-limit "
                        "in Node.js, or Nginx limit_req_zone). Enforce progressive delays or CAPTCHA after 5 failed attempts."
                    ),
                    "verification_steps": f"curl -s -X POST '{discovered_auth_endpoint}' -d 'username=test&password=invalid' -I",
                    "references": [
                        "https://cwe.mitre.org/data/definitions/307.html",
                        "https://owasp.org/www-community/controls/Blocking_Brute_Force_Attacks",
                        "https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html"
                    ],
                    "raw_evidence": f"Endpoint: {discovered_auth_endpoint}\nHeaders: {observed_rate_headers}\n429 Triggered: {rate_limiting_triggered}"
                })
            else:
                findings.append({
                    "check_id": "CHK_VULN_AUTH",
                    "title": "Authentication Endpoint Identified (Passive Audit Only)",
                    "description": (
                        f"Discovered authentication endpoint at '{discovered_auth_endpoint}'. "
                        f"No passive rate-limiting headers were declared. Active brute-force verification was omitted "
                        f"as explicit active test approval was not toggled."
                    ),
                    "severity": "informational",
                    "confidence": "inconclusive",
                    "impact": "Verification requires active bounded probing to measure threshold responses.",
                    "likelihood": "low",
                    "affected_component": f"Auth Gateway ({discovered_auth_endpoint})",
                    "remediation": "Verify that authentication gateway enforces rate limits and progressive delays.",
                    "verification_steps": f"curl -s -I '{discovered_auth_endpoint}'",
                    "references": ["https://cwe.mitre.org/data/definitions/799.html"],
                    "raw_evidence": f"Endpoint: {discovered_auth_endpoint}\nPassive Rate Headers: {list(observed_rate_headers.keys())}"
                })
        else:
            evidence["status_detail"] = "Protective rate-limiting or anti-automation signals detected."

    except Exception as e:
        status = "error"
        evidence["error"] = str(e)

    return status, evidence, findings
