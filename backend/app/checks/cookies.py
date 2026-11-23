from typing import Dict, Any, List, Tuple
from http.cookies import SimpleCookie
from backend.app.core.network import safe_fetch

async def run_check_cookie_security(target_url: str, hostname: str, port: int) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """
    Check 5: Inspects Cookie security attributes:
    - Secure
    - HttpOnly
    - SameSite (Strict / Lax)
    """
    findings = []
    evidence = {}
    status = "passed"

    resp = await safe_fetch(target_url, timeout=8.0)
    raw_cookies = resp.headers.get("set-cookie")

    if not raw_cookies:
        evidence = {"cookies_found": 0, "message": "No Set-Cookie headers observed in initial response."}
        return "passed", evidence, findings

    # SimpleCookie might split on comma if multiple cookies
    cookie_items = [c.strip() for c in raw_cookies.split("\n")] if "\n" in raw_cookies else [raw_cookies]
    analyzed_cookies = []

    for raw in cookie_items:
        lower = raw.lower()
        parts = [p.strip() for p in raw.split(";")]
        cookie_name = parts[0].split("=")[0] if parts else "Unknown"

        has_secure = "secure" in lower
        has_httponly = "httponly" in lower
        samesite_val = None
        for p in parts:
            if p.lower().startswith("samesite"):
                samesite_parts = p.split("=")
                samesite_val = samesite_parts[1].strip() if len(samesite_parts) > 1 else "Unknown"

        analyzed_cookies.append({
            "name": cookie_name,
            "has_secure": has_secure,
            "has_httponly": has_httponly,
            "samesite": samesite_val
        })

        # Findings for insecure cookie attributes
        if not has_secure:
            status = "warning"
            findings.append({
                "check_id": "CHK_COOKIES",
                "title": f"Cookie '{cookie_name}' Missing Secure Flag",
                "description": f"The cookie '{cookie_name}' was set without the 'Secure' attribute.",
                "severity": "medium",
                "confidence": "high",
                "impact": "The cookie can be transmitted over unencrypted HTTP connections, exposing session or tracking data to network interceptors.",
                "likelihood": "high",
                "affected_component": f"Cookie: {cookie_name}",
                "remediation": f"Append '; Secure' to the Set-Cookie header for '{cookie_name}'.",
                "verification_steps": f"curl -s -I {target_url} | grep -i Set-Cookie",
                "references": ["https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html#cookies_attributes"],
                "raw_evidence": f"Set-Cookie: {raw[:150]}"
            })

        if not has_httponly:
            status = "warning"
            findings.append({
                "check_id": "CHK_COOKIES",
                "title": f"Cookie '{cookie_name}' Missing HttpOnly Flag",
                "description": f"The cookie '{cookie_name}' was set without the 'HttpOnly' attribute.",
                "severity": "medium",
                "confidence": "high",
                "impact": "The cookie can be accessed by client-side JavaScript via document.cookie, making it vulnerable to session hijacking if an XSS vulnerability exists.",
                "likelihood": "high",
                "affected_component": f"Cookie: {cookie_name}",
                "remediation": f"Append '; HttpOnly' to the Set-Cookie header for '{cookie_name}'.",
                "verification_steps": f"curl -s -I {target_url} | grep -i Set-Cookie",
                "references": ["https://owasp.org/www-community/HttpOnly"],
                "raw_evidence": f"Set-Cookie: {raw[:150]}"
            })

        if not samesite_val:
            findings.append({
                "check_id": "CHK_COOKIES",
                "title": f"Cookie '{cookie_name}' Missing SameSite Attribute",
                "description": f"The cookie '{cookie_name}' does not specify a 'SameSite' attribute.",
                "severity": "low",
                "confidence": "high",
                "impact": "Without explicit SameSite=Lax or SameSite=Strict, cross-site requests may inadvertently transmit this cookie, facilitating Cross-Site Request Forgery (CSRF).",
                "likelihood": "medium",
                "affected_component": f"Cookie: {cookie_name}",
                "remediation": f"Append '; SameSite=Lax' or '; SameSite=Strict' to the Set-Cookie header for '{cookie_name}'.",
                "verification_steps": f"curl -s -I {target_url} | grep -i Set-Cookie",
                "references": ["https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Set-Cookie/SameSite"],
                "raw_evidence": f"Set-Cookie: {raw[:150]}"
            })

    evidence = {
        "cookies_found": len(analyzed_cookies),
        "analyzed_cookies": analyzed_cookies
    }

    return status, evidence, findings
