from typing import Dict, Any, List, Tuple
from backend.app.core.network import safe_fetch

async def run_check_security_headers(target_url: str, hostname: str, port: int) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """
    Check 4: Inspects core HTTP Security Response Headers:
    - Strict-Transport-Security (HSTS)
    - Content-Security-Policy (CSP)
    - X-Content-Type-Options
    - X-Frame-Options
    - Referrer-Policy
    - Permissions-Policy
    """
    findings = []
    evidence = {}
    status = "passed"

    resp = await safe_fetch(target_url, timeout=8.0)
    headers = resp.headers

    hsts = headers.get("strict-transport-security")
    csp = headers.get("content-security-policy")
    xcto = headers.get("x-content-type-options")
    xfo = headers.get("x-frame-options")
    ref_pol = headers.get("referrer-policy")
    perm_pol = headers.get("permissions-policy") or headers.get("feature-policy")

    evidence = {
        "strict-transport-security": hsts,
        "content-security-policy": "Present" if csp else None,
        "x-content-type-options": xcto,
        "x-frame-options": xfo,
        "referrer-policy": ref_pol,
        "permissions-policy": perm_pol,
        "all_security_headers_count": sum(1 for h in [hsts, csp, xcto, xfo, ref_pol, perm_pol] if h)
    }

    # 1. HSTS Check
    if not hsts:
        status = "warning"
        findings.append({
            "check_id": "CHK_SEC_HEADERS",
            "title": "Missing HTTP Strict-Transport-Security (HSTS) Header",
            "description": "The target website does not send the Strict-Transport-Security header, allowing downgrade to unencrypted HTTP.",
            "severity": "medium",
            "confidence": "high",
            "impact": "Visitors are susceptible to man-in-the-middle SSL-stripping attacks on insecure networks.",
            "likelihood": "medium",
            "affected_component": "HTTP Response Headers (HSTS)",
            "remediation": "Add the Strict-Transport-Security header with a minimum max-age of 31536000 (1 year) and includeSubDomains.",
            "verification_steps": f"curl -s -I {target_url} | grep -i Strict-Transport-Security",
            "references": ["https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Strict_Transport_Security_Cheat_Sheet.html"],
            "raw_evidence": "Strict-Transport-Security header not present in response"
        })
    else:
        # Check max-age value
        if "max-age=" in hsts.lower():
            try:
                parts = hsts.lower().split("max-age=")
                age_val = int(parts[1].split(";")[0].strip())
                if age_val < 15552000: # less than ~180 days
                    findings.append({
                        "check_id": "CHK_SEC_HEADERS",
                        "title": "Short HSTS max-age Duration Configured",
                        "description": f"The HSTS max-age is set to {age_val} seconds, which is less than the industry standard recommended minimum (31536000 seconds / 1 year).",
                        "severity": "low",
                        "confidence": "high",
                        "impact": "Security guarantee expires too quickly for infrequent visitors.",
                        "likelihood": "low",
                        "affected_component": "HTTP Response Headers (HSTS)",
                        "remediation": "Increase max-age to at least 31536000 seconds (1 year) and consider adding 'preload'.",
                        "verification_steps": f"curl -s -I {target_url} | grep -i Strict-Transport-Security",
                        "references": ["https://hstspreload.org/"],
                        "raw_evidence": f"Strict-Transport-Security: {hsts}"
                    })
            except Exception:
                pass

    # 2. X-Content-Type-Options
    if not xcto or "nosniff" not in xcto.lower():
        status = "warning"
        findings.append({
            "check_id": "CHK_SEC_HEADERS",
            "title": "Missing or Misconfigured X-Content-Type-Options Header",
            "description": "The X-Content-Type-Options header is missing or does not specify 'nosniff'.",
            "severity": "low",
            "confidence": "high",
            "impact": "Browsers may MIME-sniff response bodies away from the declared Content-Type, potentially executing untrusted user-uploaded content as script or stylesheet.",
            "likelihood": "medium",
            "affected_component": "HTTP Response Headers (MIME Sniffing)",
            "remediation": "Set 'X-Content-Type-Options: nosniff' in your web server configuration.",
            "verification_steps": f"curl -s -I {target_url} | grep -i X-Content-Type-Options",
            "references": ["https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/X-Content-Type-Options"],
            "raw_evidence": f"X-Content-Type-Options: {xcto or 'Not Present'}"
        })

    # 3. X-Frame-Options / Clickjacking
    if not xfo and not (csp and "frame-ancestors" in csp.lower()):
        status = "warning"
        findings.append({
            "check_id": "CHK_SEC_HEADERS",
            "title": "Missing Clickjacking Protection (X-Frame-Options / frame-ancestors)",
            "description": "Neither X-Frame-Options nor a CSP 'frame-ancestors' directive was detected on the main response.",
            "severity": "medium",
            "confidence": "high",
            "impact": "The site can be embedded in an attacker's iframe, enabling Clickjacking attacks where users are tricked into clicking invisible interface elements.",
            "likelihood": "medium",
            "affected_component": "Framing Policy",
            "remediation": "Set 'X-Frame-Options: DENY' or 'SAMEORIGIN', or use CSP directive 'frame-ancestors 'self''.",
            "verification_steps": f"curl -s -I {target_url} | grep -Ei 'x-frame-options|content-security-policy'",
            "references": ["https://cheatsheetseries.owasp.org/cheatsheets/Clickjacking_Defense_Cheat_Sheet.html"],
            "raw_evidence": f"X-Frame-Options: {xfo or 'Not Present'}"
        })

    # 4. Content-Security-Policy Presence
    if not csp:
        status = "warning"
        findings.append({
            "check_id": "CHK_SEC_HEADERS",
            "title": "Missing Content-Security-Policy (CSP) Header",
            "description": "The website does not implement a Content-Security-Policy header to restrict content origins.",
            "severity": "medium",
            "confidence": "high",
            "impact": "Lack of CSP significantly increases susceptibility to Cross-Site Scripting (XSS) and data exfiltration.",
            "likelihood": "high",
            "affected_component": "HTTP Response Headers (CSP)",
            "remediation": "Implement a restrictive Content-Security-Policy (e.g., default-src 'self'; script-src 'self'; object-src 'none').",
            "verification_steps": f"curl -s -I {target_url} | grep -i Content-Security-Policy",
            "references": ["https://developer.mozilla.org/en-US/docs/Web/HTTP/CSP"],
            "raw_evidence": "Content-Security-Policy header not present"
        })

    # 5. Referrer-Policy
    if not ref_pol:
        findings.append({
            "check_id": "CHK_SEC_HEADERS",
            "title": "Missing Referrer-Policy Header",
            "description": "No Referrer-Policy header is configured on the website.",
            "severity": "low",
            "confidence": "high",
            "impact": "Full URLs containing sensitive query parameters, tokens, or IDs may be leaked to external sites via the Referer header.",
            "likelihood": "medium",
            "affected_component": "HTTP Response Headers (Referrer)",
            "remediation": "Set 'Referrer-Policy: strict-origin-when-cross-origin' or 'no-referrer'.",
            "verification_steps": f"curl -s -I {target_url} | grep -i Referrer-Policy",
            "references": ["https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Referrer-Policy"],
            "raw_evidence": "Referrer-Policy header not present"
        })

    # 6. Permissions-Policy
    if not perm_pol:
        findings.append({
            "check_id": "CHK_SEC_HEADERS",
            "title": "Missing Permissions-Policy Header",
            "description": "No Permissions-Policy header is configured to control browser hardware access (camera, microphone, geolocation).",
            "severity": "informational",
            "confidence": "high",
            "impact": "Browser features are governed by default browser permissions rather than explicit defense-in-depth policies.",
            "likelihood": "low",
            "affected_component": "HTTP Response Headers (Permissions-Policy)",
            "remediation": "Define a Permissions-Policy header (e.g., camera=(), microphone=(), geolocation=()).",
            "verification_steps": f"curl -s -I {target_url} | grep -i Permissions-Policy",
            "references": ["https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Permissions-Policy"],
            "raw_evidence": "Permissions-Policy header not present"
        })

    if not findings:
        status = "passed"

    return status, evidence, findings
