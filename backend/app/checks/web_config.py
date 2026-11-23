from typing import Dict, Any, List, Tuple
from backend.app.core.network import safe_fetch

async def run_check_web_config(target_url: str, hostname: str, port: int) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """
    Check 10: Basic Web Server & HTTP Configuration inspection:
    - Status code, latency
    - Content-Type charset specification
    - Cross-Origin Isolation headers (COOP, CORP)
    - Cache-Control on landing page
    """
    findings = []
    evidence = {}
    status = "passed"

    resp = await safe_fetch(target_url, timeout=8.0)
    headers = resp.headers

    content_type = headers.get("content-type", "")
    cache_control = headers.get("cache-control", "")
    coop = headers.get("cross-origin-opener-policy")
    corp = headers.get("cross-origin-resource-policy")

    evidence = {
        "status_code": resp.status_code,
        "latency_ms": resp.latency_ms,
        "content_type": content_type,
        "cache_control": cache_control,
        "cross_origin_opener_policy": coop,
        "cross_origin_resource_policy": corp
    }

    # Missing charset in HTML
    if "text/html" in content_type and "charset" not in content_type.lower():
        findings.append({
            "check_id": "CHK_WEB_CONFIG",
            "title": "Content-Type Missing Explicit Charset Parameter",
            "description": f"The Content-Type header '{content_type}' does not declare a character encoding (e.g. charset=UTF-8).",
            "severity": "low",
            "confidence": "high",
            "impact": "Legacy or non-standard user agents might misinterpret character encodings (e.g., UTF-7 sniffing), potentially circumventing sanitization filters.",
            "likelihood": "low",
            "affected_component": "HTTP Response Headers (Content-Type)",
            "remediation": "Append '; charset=utf-8' to the Content-Type header.",
            "verification_steps": f"curl -s -I {target_url} | grep -i Content-Type",
            "references": ["https://owasp.org/www-community/attacks/xss/#character-encoding-exploits"],
            "raw_evidence": f"Content-Type: {content_type}"
        })

    # Missing Cross-Origin isolation
    if not coop:
        findings.append({
            "check_id": "CHK_WEB_CONFIG",
            "title": "Cross-Origin-Opener-Policy (COOP) Not Configured",
            "description": "The site does not set the Cross-Origin-Opener-Policy (COOP) header to isolate browsing contexts.",
            "severity": "informational",
            "confidence": "high",
            "impact": "Other cross-origin windows can open the application and retain a reference to window.opener, enabling side-channel leakage (Spectre-class browser timing attacks).",
            "likelihood": "low",
            "affected_component": "Browsing Context Isolation (COOP)",
            "remediation": "Configure 'Cross-Origin-Opener-Policy: same-origin' or 'same-origin-allow-popups'.",
            "verification_steps": f"curl -s -I {target_url} | grep -i Cross-Origin-Opener-Policy",
            "references": ["https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Cross-Origin-Opener-Policy"],
            "raw_evidence": "Cross-Origin-Opener-Policy header absent"
        })

    return status, evidence, findings


async def run_check_security_txt(target_url: str, hostname: str, port: int) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """
    Check 11: Checks RFC 9116 security.txt vulnerability disclosure file availability.
    Treated strictly as Informational.
    """
    findings = []
    evidence = {}
    status = "passed"

    sec_url = f"https://{hostname}/.well-known/security.txt"
    try:
        resp = await safe_fetch(sec_url, timeout=3.0)
        has_security_txt = resp.status_code == 200 and ("contact:" in resp.text.lower() or "expires:" in resp.text.lower())
        
        evidence = {
            "tested_url": sec_url,
            "status_code": resp.status_code,
            "has_security_txt": has_security_txt,
            "snippet": resp.text[:200] if has_security_txt else None
        }

        if not has_security_txt:
            # Informational only as specified in prompt
            findings.append({
                "check_id": "CHK_SECURITY_TXT",
                "title": "security.txt Vulnerability Disclosure Policy Missing (RFC 9116)",
                "description": f"No RFC 9116 security.txt file was detected at {sec_url} (HTTP {resp.status_code}).",
                "severity": "informational",
                "confidence": "high",
                "impact": "White-hat security researchers looking to report discovered vulnerabilities lack a standard contact channel or PGP key.",
                "likelihood": "low",
                "affected_component": "Vulnerability Disclosure Program",
                "remediation": "Publish a security.txt file at /.well-known/security.txt containing Contact and Expires fields per RFC 9116.",
                "verification_steps": f"curl -s {sec_url}",
                "references": ["https://datatracker.ietf.org/doc/html/rfc9116", "https://securitytxt.org/"],
                "raw_evidence": f"HTTP {resp.status_code} at {sec_url}"
            })
    except Exception as e:
        evidence = {"tested_url": sec_url, "error": str(e), "has_security_txt": False}
        findings.append({
            "check_id": "CHK_SECURITY_TXT",
            "title": "security.txt Endpoint Inaccessible",
            "description": f"Could not query {sec_url}: {str(e)}",
            "severity": "informational",
            "confidence": "medium",
            "impact": "Security researchers may find it harder to coordinate responsible vulnerability disclosure.",
            "likelihood": "low",
            "affected_component": "Vulnerability Disclosure Program",
            "remediation": "Create and publish a /.well-known/security.txt file.",
            "verification_steps": f"curl -s {sec_url}",
            "references": ["https://securitytxt.org/"],
            "raw_evidence": f"Error: {str(e)}"
        })

    return status, evidence, findings
