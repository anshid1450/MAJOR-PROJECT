import re
from typing import Dict, Any, List, Tuple
from backend.app.core.network import safe_fetch

async def run_check_server_exposure(target_url: str, hostname: str, port: int) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """
    Check 7: Inspects Server and X-Powered-By headers for version disclosure.
    """
    findings = []
    evidence = {}
    status = "passed"

    resp = await safe_fetch(target_url, timeout=8.0)
    headers = resp.headers

    server_hdr = headers.get("server")
    powered_by = headers.get("x-powered-by")
    aspnet_ver = headers.get("x-aspnet-version")

    evidence = {
        "server": server_hdr,
        "x-powered-by": powered_by,
        "x-aspnet-version": aspnet_ver
    }

    # Detect detailed version numbers (e.g. Apache/2.4.41, nginx/1.18.0, PHP/7.4.3)
    version_pattern = re.compile(r"[\d]+\.[\d]+(\.[\d]+)?")

    if server_hdr and version_pattern.search(server_hdr):
        status = "warning"
        findings.append({
            "check_id": "CHK_SERVER_EXPOSURE",
            "title": f"Detailed Web Server Software Version Disclosed ('{server_hdr}')",
            "description": f"The Server header reveals exact software version information: '{server_hdr}'.",
            "severity": "low",
            "confidence": "high",
            "impact": "Aids automated reconnaissance; attackers can query public CVE databases for known unpatched exploits targeting this specific release.",
            "likelihood": "high",
            "affected_component": "HTTP Response Headers (Server)",
            "remediation": "Configure web server to suppress banner tokens (e.g., in Nginx set 'server_tokens off;', in Apache set 'ServerTokens Prod' and 'ServerSignature Off').",
            "verification_steps": f"curl -s -I {target_url} | grep -i Server",
            "references": ["https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/01-Information_Gathering/02-Fingerprint_Web_Server"],
            "raw_evidence": f"Server: {server_hdr}"
        })

    if powered_by:
        status = "warning"
        findings.append({
            "check_id": "CHK_SERVER_EXPOSURE",
            "title": f"Application Framework Disclosed via X-Powered-By ('{powered_by}')",
            "description": f"The website advertises its application technology stack via the X-Powered-By header: '{powered_by}'.",
            "severity": "low",
            "confidence": "high",
            "impact": "Exposes underlying frameworks (e.g. Express, PHP, ASP.NET), narrowing the attack vector for targeted framework-specific exploits.",
            "likelihood": "high",
            "affected_component": "HTTP Response Headers (X-Powered-By)",
            "remediation": "Remove the X-Powered-By header at the application framework level (e.g., app.disable('x-powered-by') in Express or expose_php = Off in php.ini).",
            "verification_steps": f"curl -s -I {target_url} | grep -i X-Powered-By",
            "references": ["https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html"],
            "raw_evidence": f"X-Powered-By: {powered_by}"
        })

    return status, evidence, findings


async def run_check_info_disclosure(target_url: str, hostname: str, port: int) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """
    Check 8: Checks for sensitive response headers and obvious publicly exposed metadata.
    Avoids intrusive fuzzing. Inspects authorized response body for leaked internal IPs and debug traces.
    """
    findings = []
    evidence = {}
    status = "passed"

    resp = await safe_fetch(target_url, timeout=8.0)
    headers = resp.headers
    body = resp.text

    suspicious_headers = []
    for k, v in headers.items():
        if any(term in k.lower() for term in ["x-debug", "x-backend", "x-internal", "x-runtime-env", "x-amz-request-id-2"]):
            suspicious_headers.append(f"{k}: {v}")

    # Check for internal IP leak in headers or visible text
    internal_ip_regex = re.compile(r"\b(10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(1[6-9]|2\d|3[0-1])\.\d{1,3}\.\d{1,3})\b")
    ip_leaks = internal_ip_regex.findall(str(headers))

    # Check for debug stack trace snippets in initial HTML
    stack_trace_indicators = ["Traceback (most recent call last):", "Fatal error:", "Uncaught Exception", "NullPointerException", "SQLSTATE["]
    stack_leaks = [ind for ind in stack_trace_indicators if ind in body]

    evidence = {
        "suspicious_headers_count": len(suspicious_headers),
        "suspicious_headers": suspicious_headers,
        "internal_ips_detected": list(set(ip_leaks)),
        "stack_trace_signatures": stack_leaks
    }

    if suspicious_headers:
        status = "warning"
        findings.append({
            "check_id": "CHK_INFO_DISCLOSURE",
            "title": "Internal Debug or Backend Infrastructure Headers Detected",
            "description": f"The response leaked infrastructure metadata headers: {', '.join(suspicious_headers[:3])}.",
            "severity": "low",
            "confidence": "high",
            "impact": "Exposes internal architecture, routing, or debugging utilities to external parties.",
            "likelihood": "medium",
            "affected_component": "HTTP Response Headers",
            "remediation": "Strip internal diagnostics and debugging headers at your edge reverse proxy or load balancer.",
            "verification_steps": f"curl -s -I {target_url}",
            "references": ["https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/01-Information_Gathering/03-Review_Webserver_Metafiles_for_Information_Leakage"],
            "raw_evidence": f"Headers: {', '.join(suspicious_headers)}"
        })

    if stack_leaks:
        status = "warning"
        findings.append({
            "check_id": "CHK_INFO_DISCLOSURE",
            "title": "Publicly Visible Application Stack Trace or Debug Error",
            "description": f"The response page contains unhandled exception traces or error messages: {', '.join(stack_leaks)}.",
            "severity": "high",
            "confidence": "high",
            "impact": "Provides attackers with exact source code paths, variable states, and SQL/framework exceptions facilitating exploitation.",
            "likelihood": "high",
            "affected_component": "Application Error Handler",
            "remediation": "Disable debug mode in production (e.g. DEBUG=False) and display generic custom error pages.",
            "verification_steps": f"curl -s {target_url} | grep -i '{stack_leaks[0]}'",
            "references": ["https://owasp.org/www-community/Improper_Error_Handling"],
            "raw_evidence": f"Signatures found: {stack_leaks}"
        })

    return status, evidence, findings
