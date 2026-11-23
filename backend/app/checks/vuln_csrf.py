import re
import urllib.parse
from typing import Dict, Any, List, Tuple, Optional
from backend.app.core.network import safe_fetch

CSRF_TOKEN_PATTERNS = [
    r"name=[\"']?(?:[a-zA-Z0-9_\-]*csrf[a-zA-Z0-9_\-]*|_token|authenticity_token|__requestverificationtoken)[\"']?",
    r"csrf_token",
    r"xsrf_token",
    r"anti-forgery"
]

async def run_check_csrf(
    target_url: str,
    hostname: str,
    port: int,
    context: Optional[Dict[str, Any]] = None
) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """
    Vulnerability Check: Cross-Site Request Forgery (CSRF) Assessment
    CWE-352 | OWASP Top 10 A01:2021-Broken Access Control

    Safety & Methodology:
    1. Inspects HTML markup for state-changing forms (method="POST" or method="put").
    2. Audits form fields for standard anti-CSRF synchronization tokens.
    3. Evaluates session cookie SameSite attributes (SameSite=Strict/Lax vs SameSite=None).
    4. Audits Cross-Origin Resource Sharing (CORS) wildcard configurations.
    5. Does not execute unauthorized state-changing actions.
    """
    findings: List[Dict[str, Any]] = []
    evidence: Dict[str, Any] = {}
    status = "passed"
    allow_local = bool(context and context.get("allow_local"))

    try:
        resp = await safe_fetch(target_url, timeout=6.0, allow_local=allow_local)
        body = resp.text
        headers = resp.headers

        # 1. Search for state-changing forms in HTML
        # Extract <form ...> tags
        form_matches = re.findall(r"<form\b[^>]*>(.*?)</form>", body, re.IGNORECASE | re.DOTALL)
        total_forms = len(form_matches)
        post_forms_without_csrf = []

        for idx, form_content in enumerate(form_matches):
            form_tag_match = re.search(r"<form\b([^>]*)>", body, re.IGNORECASE)
            form_attrs = form_tag_match.group(1).lower() if form_tag_match else ""

            # Check if form uses state-changing method POST
            is_post_form = 'method="post"' in form_attrs or "method='post'" in form_attrs or 'method=post' in form_attrs

            if is_post_form:
                # Check for CSRF token in input fields
                has_csrf_token = any(re.search(pat, form_content, re.IGNORECASE) for pat in CSRF_TOKEN_PATTERNS)
                if not has_csrf_token:
                    post_forms_without_csrf.append(f"Form #{idx + 1}")

        # 2. Check Set-Cookie headers for SameSite attribute
        raw_cookie = headers.get("set-cookie", "").lower()
        has_samesite_cookie = "samesite=strict" in raw_cookie or "samesite=lax" in raw_cookie

        # 3. Check CORS headers
        cors_origin = headers.get("access-control-allow-origin", "")
        cors_creds = headers.get("access-control-allow-credentials", "").lower() == "true"
        insecure_cors = (cors_origin == "*" and cors_creds) or (cors_origin and "null" in cors_origin.lower())

        evidence["total_forms_detected"] = total_forms
        evidence["post_forms_without_csrf_count"] = len(post_forms_without_csrf)
        evidence["post_forms_without_csrf"] = post_forms_without_csrf
        evidence["cookie_samesite_defense_observed"] = has_samesite_cookie
        evidence["cors_allow_origin"] = cors_origin
        evidence["cors_allow_credentials"] = cors_creds

        if post_forms_without_csrf and not has_samesite_cookie:
            status = "failed"
            findings.append({
                "check_id": "CHK_VULN_CSRF",
                "title": f"State-Changing Forms Lack Anti-CSRF Tokens ({len(post_forms_without_csrf)} detected)",
                "description": (
                    f"Identified {len(post_forms_without_csrf)} HTML form(s) using POST method that lack anti-CSRF token inputs. "
                    f"Furthermore, session cookies do not declare SameSite=Strict or SameSite=Lax attributes."
                ),
                "severity": "high",
                "confidence": "confirmed",
                "impact": (
                    "An attacker can host a malicious webpage that induces an authenticated victim's browser to submit "
                    "unauthorized requests (e.g. changing email, password, or submitting payments) without their knowledge."
                ),
                "likelihood": "high",
                "affected_component": f"HTML Forms ({target_url})",
                "remediation": (
                    "Implement synchronizer token pattern (e.g. CSRF middleware in Express, Django CSRF, or Spring Security). "
                    "Ensure all session cookies include 'SameSite=Lax' or 'SameSite=Strict'."
                ),
                "verification_steps": f"curl -s '{target_url}' | grep -i '<form'",
                "references": [
                    "https://cwe.mitre.org/data/definitions/352.html",
                    "https://owasp.org/www-community/attacks/csrf",
                    "https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html"
                ],
                "raw_evidence": f"Forms lacking CSRF token: {', '.join(post_forms_without_csrf)}\nSet-Cookie: {raw_cookie or 'None'}"
            })
        elif post_forms_without_csrf and has_samesite_cookie:
            status = "warning"
            findings.append({
                "check_id": "CHK_VULN_CSRF",
                "title": "Forms Lack Anti-CSRF Token (Partially Mitigated by SameSite Cookie)",
                "description": (
                    f"Form inputs do not contain explicit synchronizer CSRF tokens, but session cookies declare "
                    f"SameSite protection, offering partial defense against top-level cross-site POST submissions."
                ),
                "severity": "medium",
                "confidence": "probable",
                "impact": "Relying solely on cookie SameSite attributes can leave users vulnerable in older browser clients or top-level GET navigation.",
                "likelihood": "low",
                "affected_component": f"HTML Forms ({target_url})",
                "remediation": "Deploy defense-in-depth: combine SameSite cookie attributes with cryptographically random anti-CSRF form tokens.",
                "verification_steps": f"curl -s '{target_url}' | grep -i '<form'",
                "references": ["https://cwe.mitre.org/data/definitions/352.html"],
                "raw_evidence": f"Forms lacking tokens: {', '.join(post_forms_without_csrf)}\nSameSite Header: {raw_cookie}"
            })

        if insecure_cors:
            status = "failed"
            findings.append({
                "check_id": "CHK_VULN_CSRF",
                "title": "Insecure Cross-Origin Resource Sharing (CORS) Configuration",
                "description": (
                    f"Access-Control-Allow-Origin is configured insecurely ({cors_origin}) while allowing "
                    f"credentials ({cors_creds}), exposing authenticated responses to arbitrary origins."
                ),
                "severity": "high",
                "confidence": "confirmed",
                "impact": "Malicious websites can issue authenticated cross-origin requests and read sensitive response data.",
                "likelihood": "high",
                "affected_component": "HTTP Headers (CORS)",
                "remediation": "Restrict Access-Control-Allow-Origin to trusted domains. Never use wildcard origin with credentials.",
                "verification_steps": f"curl -s -I -H 'Origin: https://evil.com' '{target_url}' | grep -i 'access-control'",
                "references": ["https://portswigger.net/web-security/cors"],
                "raw_evidence": f"Access-Control-Allow-Origin: {cors_origin}\nAccess-Control-Allow-Credentials: {cors_creds}"
            })

    except Exception as e:
        status = "error"
        evidence["error"] = str(e)

    return status, evidence, findings
