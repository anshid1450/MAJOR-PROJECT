from typing import Dict, Any, List, Tuple
from backend.app.core.network import safe_fetch

async def run_check_csp_deep(target_url: str, hostname: str, port: int) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """
    Check 9: Deep Content-Security-Policy (CSP) syntax and directive analysis.
    """
    findings = []
    evidence = {}
    status = "passed"

    resp = await safe_fetch(target_url, timeout=8.0)
    csp_header = resp.headers.get("content-security-policy")
    csp_report_only = resp.headers.get("content-security-policy-report-only")

    if not csp_header:
        if csp_report_only:
            evidence = {"mode": "report-only", "header": csp_report_only}
            findings.append({
                "check_id": "CHK_CSP_DEEP",
                "title": "Content-Security-Policy in Report-Only Mode",
                "description": "CSP is present but only in 'Content-Security-Policy-Report-Only' mode. Violations are reported but not blocked by browsers.",
                "severity": "low",
                "confidence": "high",
                "impact": "Exploits such as XSS are observed rather than prevented.",
                "likelihood": "medium",
                "affected_component": "CSP Enforcement",
                "remediation": "Transition CSP to the enforced 'Content-Security-Policy' header once reporting logs show clean operations.",
                "verification_steps": f"curl -s -I {target_url} | grep -i Content-Security-Policy",
                "references": ["https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Content-Security-Policy-Report-Only"],
                "raw_evidence": f"CSP Report-Only: {csp_report_only[:150]}"
            })
            return "warning", evidence, findings
        else:
            return "passed", {"csp_present": False, "note": "Checked in headers check"}, findings

    # Parse directives
    directives: Dict[str, List[str]] = {}
    for part in csp_header.split(";"):
        part = part.strip()
        if not part:
            continue
        tokens = part.split()
        dir_name = tokens[0].lower()
        dir_values = tokens[1:]
        directives[dir_name] = dir_values

    evidence = {
        "directive_count": len(directives),
        "directives": directives,
        "raw_csp": csp_header
    }

    # Analyze weaknesses
    script_src = directives.get("script-src", directives.get("default-src", []))
    default_src = directives.get("default-src")
    object_src = directives.get("object-src")
    base_uri = directives.get("base-uri")

    # 1. unsafe-inline
    if "'unsafe-inline'" in script_src:
        status = "warning"
        findings.append({
            "check_id": "CHK_CSP_DEEP",
            "title": "CSP Contains 'unsafe-inline' in Script Policy",
            "description": "The Content-Security-Policy allows 'unsafe-inline' scripts, permitting inline <script> execution.",
            "severity": "medium",
            "confidence": "high",
            "impact": "Substantially undermines CSP XSS defenses; injected script payloads will be executed by the browser.",
            "likelihood": "high",
            "affected_component": "CSP script-src Directive",
            "remediation": "Remove 'unsafe-inline' and adopt cryptographic nonces (e.g. 'nonce-rAnd0m') or hashes for required inline scripts.",
            "verification_steps": f"curl -s -I {target_url} | grep -i Content-Security-Policy",
            "references": ["https://cheatsheetseries.owasp.org/cheatsheets/Content_Security_Policy_Cheat_Sheet.html"],
            "raw_evidence": f"script-src: {' '.join(script_src)}"
        })

    # 2. unsafe-eval
    if "'unsafe-eval'" in script_src:
        status = "warning"
        findings.append({
            "check_id": "CHK_CSP_DEEP",
            "title": "CSP Contains 'unsafe-eval' Keyword",
            "description": "The Content-Security-Policy includes 'unsafe-eval', allowing dynamic code evaluation via eval(), setTimeout(string), etc.",
            "severity": "low",
            "confidence": "high",
            "impact": "Permits DOM-based code execution vulnerabilities if untrusted input is passed to dynamic evaluation functions.",
            "likelihood": "medium",
            "affected_component": "CSP script-src Directive",
            "remediation": "Refactor application code to avoid eval() and remove 'unsafe-eval' from your policy.",
            "verification_steps": f"curl -s -I {target_url} | grep -i Content-Security-Policy",
            "references": ["https://content-security-policy.com/unsafe-eval/"],
            "raw_evidence": f"script-src: {' '.join(script_src)}"
        })

    # 3. Wildcard script source
    if "*" in script_src or "http:" in script_src:
        status = "warning"
        findings.append({
            "check_id": "CHK_CSP_DEEP",
            "title": "Overly Permissive Wildcard '*' in CSP Script Sources",
            "description": "The CSP script-src includes '*' or 'http:', allowing scripts to be loaded from arbitrary unauthenticated domains.",
            "severity": "high",
            "confidence": "high",
            "impact": "Attackers can host script payloads on any domain and execute them in victim browser sessions.",
            "likelihood": "high",
            "affected_component": "CSP script-src Directive",
            "remediation": "Replace wildcard sources with specific trusted origins.",
            "verification_steps": f"curl -s -I {target_url} | grep -i Content-Security-Policy",
            "references": ["https://developer.mozilla.org/en-US/docs/Web/HTTP/CSP"],
            "raw_evidence": f"script-src: {' '.join(script_src)}"
        })

    # 4. Missing object-src 'none'
    if not object_src or ("'none'" not in object_src):
        findings.append({
            "check_id": "CHK_CSP_DEEP",
            "title": "CSP Missing Explicit 'object-src 'none'' Restriction",
            "description": "The policy does not explicitly restrict plugin/object execution (<object>, <embed>, <applet>).",
            "severity": "low",
            "confidence": "high",
            "impact": "Potential execution of legacy plugin-based malicious objects.",
            "likelihood": "low",
            "affected_component": "CSP object-src Directive",
            "remediation": "Add 'object-src 'none';' to your Content-Security-Policy.",
            "verification_steps": f"curl -s -I {target_url} | grep -i Content-Security-Policy",
            "references": ["https://cheatsheetseries.owasp.org/cheatsheets/Content_Security_Policy_Cheat_Sheet.html"],
            "raw_evidence": f"object-src: {' '.join(object_src) if object_src else 'None'}"
        })

    # 5. Missing base-uri
    if not base_uri:
        findings.append({
            "check_id": "CHK_CSP_DEEP",
            "title": "CSP Missing 'base-uri' Directive",
            "description": "The policy does not restrict document base URL modifications via HTML <base href> tags.",
            "severity": "informational",
            "confidence": "high",
            "impact": "An attacker with HTML injection could alter the base URI, redirecting relative script imports to an attacker-controlled origin.",
            "likelihood": "low",
            "affected_component": "CSP base-uri Directive",
            "remediation": "Add 'base-uri 'self';' to your Content-Security-Policy.",
            "verification_steps": f"curl -s -I {target_url} | grep -i Content-Security-Policy",
            "references": ["https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Content-Security-Policy/base-uri"],
            "raw_evidence": "base-uri directive not defined"
        })

    return status, evidence, findings
