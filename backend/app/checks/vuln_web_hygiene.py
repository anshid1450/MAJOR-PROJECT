import re
import urllib.parse
from typing import Dict, Any, List, Tuple, Optional
from backend.app.core.network import safe_fetch

# Strict, bounded allowlist of common exposed configuration and backup paths
SENSITIVE_FILES_ALLOWLIST = [
    ("/.env", "Environment Variables Configuration File", "critical", "Contains database credentials, API secret keys, and application tokens."),
    ("/.git/HEAD", "Exposed Git Source Code Repository", "high", "Allows reconstruction of complete application source code history."),
    ("/docker-compose.yml", "Docker Container Orchestration Manifest", "high", "Reveals internal service architecture and environment definitions."),
    ("/backup.sql", "Raw SQL Database Backup Dump", "critical", "Exposes complete database schema and confidential table records."),
    ("/web.config", "IIS Web Configuration File", "medium", "Exposes server URL rewrite rules and internal handlers."),
    ("/phpinfo.php", "PHP Diagnostic Configuration Page", "medium", "Reveals detailed server PHP environment, extensions, and server paths.")
]

COMMON_DIRECTORIES = [
    "/static/",
    "/images/",
    "/uploads/",
    "/backup/",
    "/files/"
]

REDIRECT_PARAMS = ["redirect", "url", "next", "return_to", "dest", "continue", "target"]

# Curated dependency vulnerabilities knowledge mapping
KNOWN_CVE_DATABASE = [
    (r"jquery\/(1\.[0-8]\.[0-9]|2\.[0-1]\.[0-9])", "jQuery < 3.0.0", "CVE-2015-9251", "Cross-Site Scripting (XSS) via parseHTML()", "medium"),
    (r"apache\/2\.4\.(4[0-9]|50)\b", "Apache HTTP Server 2.4.49/2.4.50", "CVE-2021-41773", "Path Traversal and Remote Code Execution", "critical"),
    (r"php\/([5-7]\.[0-3]\.[0-9])", "Outdated PHP Engine (< 7.4)", "End-of-Life PHP", "Unsupported PHP runtime version with multiple unpatched vulnerabilities", "high")
]

async def run_check_dir_listing(
    target_url: str,
    hostname: str,
    port: int,
    context: Optional[Dict[str, Any]] = None
) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """Checks for enabled directory indexing on common server directories."""
    findings = []
    evidence = {}
    status = "passed"
    allow_local = bool(context and context.get("allow_local"))

    parsed = urllib.parse.urlparse(target_url)
    origin = f"{parsed.scheme}://{parsed.netloc}"

    exposed_dirs = []
    for d in COMMON_DIRECTORIES:
        resp = await safe_fetch(f"{origin}{d}", timeout=4.0, allow_local=allow_local)
        if resp.status_code == 200:
            body_lower = resp.text.lower()
            if "index of /" in body_lower or "<title>index of" in body_lower or "[to parent directory]" in body_lower:
                exposed_dirs.append(d)

    evidence["exposed_directories"] = exposed_dirs

    if exposed_dirs:
        status = "warning"
        findings.append({
            "check_id": "CHK_VULN_DIR_LISTING",
            "title": f"Directory Listing Enabled ({', '.join(exposed_dirs)})",
            "description": f"The web server displays index directory browsing for: {', '.join(exposed_dirs)}.",
            "severity": "medium",
            "confidence": "confirmed",
            "impact": "Attackers can browse directory contents, discover unlinked files, and locate backup artifacts.",
            "likelihood": "high",
            "affected_component": f"Directory Indexing ({origin})",
            "remediation": "Disable directory listing (e.g. 'Options -Indexes' in Apache, or 'autoindex off;' in Nginx).",
            "verification_steps": f"curl -s '{origin}{exposed_dirs[0]}'",
            "references": ["https://cwe.mitre.org/data/definitions/548.html"],
            "raw_evidence": f"Exposed directories: {exposed_dirs}"
        })

    return status, evidence, findings

async def run_check_exposed_files(
    target_url: str,
    hostname: str,
    port: int,
    context: Optional[Dict[str, Any]] = None
) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """Checks for exposed sensitive configuration and backup files using strict allowlist."""
    findings = []
    evidence = {}
    status = "passed"
    allow_local = bool(context and context.get("allow_local"))

    parsed = urllib.parse.urlparse(target_url)
    origin = f"{parsed.scheme}://{parsed.netloc}"

    detected_files = []
    for path, label, sev, impact in SENSITIVE_FILES_ALLOWLIST:
        resp = await safe_fetch(f"{origin}{path}", timeout=4.0, allow_local=allow_local)
        # Verify it's not a generic 404 or custom HTML error page returning 200
        if resp.status_code == 200 and len(resp.text) > 0:
            is_valid_exposure = False
            if path == "/.env" and ("=" in resp.text or "KEY" in resp.text or "APP_" in resp.text or "DATABASE" in resp.text):
                is_valid_exposure = True
            elif path == "/.git/HEAD" and ("ref:" in resp.text):
                is_valid_exposure = True
            elif path == "/docker-compose.yml" and ("services:" in resp.text or "version:" in resp.text):
                is_valid_exposure = True
            elif path == "/backup.sql" and ("CREATE TABLE" in resp.text or "INSERT INTO" in resp.text):
                is_valid_exposure = True
            elif path == "/phpinfo.php" and ("phpinfo()" in resp.text or "PHP Version" in resp.text):
                is_valid_exposure = True

            if is_valid_exposure:
                detected_files.append((path, label, sev, impact))

    evidence["exposed_sensitive_files"] = [f[0] for f in detected_files]

    for path, label, sev, impact in detected_files:
        status = "failed" if sev in ("critical", "high") else "warning"
        findings.append({
            "check_id": "CHK_VULN_EXPOSED_FILES",
            "title": f"Exposed Sensitive File: {label} ({path})",
            "description": f"The sensitive file at {origin}{path} is publicly downloadable without authentication.",
            "severity": sev,
            "confidence": "confirmed",
            "impact": impact,
            "likelihood": "high",
            "affected_component": f"Sensitive File ({path})",
            "remediation": f"Remove {path} from the web root immediately and configure server deny rules.",
            "verification_steps": f"curl -s -i '{origin}{path}'",
            "references": [
                "https://cwe.mitre.org/data/definitions/200.html",
                "https://owasp.org/Top10/A05_2021-Security_Misconfiguration/"
            ],
            "raw_evidence": f"File: {path} returned HTTP 200 with valid file signature."
        })

    return status, evidence, findings

async def run_check_http_methods(
    target_url: str,
    hostname: str,
    port: int,
    context: Optional[Dict[str, Any]] = None
) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """Audits supported HTTP methods via OPTIONS request."""
    findings = []
    evidence = {}
    status = "passed"
    allow_local = bool(context and context.get("allow_local"))

    try:
        resp = await safe_fetch(target_url, method="OPTIONS", timeout=5.0, allow_local=allow_local)
        allow_hdr = resp.headers.get("allow", "") or resp.headers.get("public", "")
        evidence["allow_header"] = allow_hdr

        methods = [m.strip().upper() for m in allow_hdr.split(",") if m.strip()]
        evidence["supported_methods"] = methods

        if "TRACE" in methods or "TRACK" in methods:
            status = "warning"
            findings.append({
                "check_id": "CHK_VULN_HTTP_METHODS",
                "title": "Insecure HTTP TRACE/TRACK Method Enabled",
                "description": "The web server permits the HTTP TRACE method, enabling Cross-Site Tracing (XST) attacks.",
                "severity": "medium",
                "confidence": "confirmed",
                "impact": "Can allow attackers to steal HttpOnly cookies via reflected headers in XST attacks.",
                "likelihood": "medium",
                "affected_component": "HTTP Method Configuration (TRACE)",
                "remediation": "Disable TRACE method in web server configuration (e.g. 'TraceEnable off' in Apache).",
                "verification_steps": f"curl -s -X TRACE -I '{target_url}'",
                "references": ["https://owasp.org/www-community/attacks/Cross_Site_Tracing"],
                "raw_evidence": f"Allow Header: {allow_hdr}"
            })
    except Exception as e:
        status = "error"
        evidence["error"] = str(e)

    return status, evidence, findings

async def run_check_open_redirect(
    target_url: str,
    hostname: str,
    port: int,
    context: Optional[Dict[str, Any]] = None
) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """Audits redirect parameters with a safe destination."""
    findings = []
    evidence = {}
    status = "passed"
    allow_local = bool(context and context.get("allow_local"))

    parsed = urllib.parse.urlparse(target_url)
    existing_params = urllib.parse.parse_qs(parsed.query)

    redirect_params = [k for k in existing_params.keys() if any(term in k.lower() for term in REDIRECT_PARAMS)]
    if not redirect_params:
        redirect_params = ["redirect", "url", "next"]

    base_endpoint = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
    safe_destination = "https://example.com/cs_safe_redirect_test"

    for param in redirect_params[:2]:
        test_params = dict(existing_params) if existing_params else {}
        test_params[param] = safe_destination

        resp = await safe_fetch(base_endpoint, params=test_params, follow_redirects=False, timeout=5.0, allow_local=allow_local)
        location = resp.headers.get("location", "")

        if resp.status_code in (301, 302, 303, 307, 308) and "example.com" in location:
            status = "failed"
            findings.append({
                "check_id": "CHK_VULN_OPEN_REDIRECT",
                "title": f"Open Redirect Vulnerability in Parameter '{param}'",
                "description": (
                    f"The endpoint at {base_endpoint} redirects users directly to arbitrary destinations "
                    f"specified in parameter '{param}' (Location: {location})."
                ),
                "severity": "medium",
                "confidence": "confirmed",
                "impact": "Attackers can construct convincing phishing links using the trusted domain name.",
                "likelihood": "high",
                "affected_component": f"Redirect Parameter: {param} ({base_endpoint})",
                "remediation": "Validate target redirection destinations against a trusted domain allowlist.",
                "verification_steps": f"curl -s -I '{base_endpoint}?{param}={urllib.parse.quote(safe_destination)}'",
                "references": ["https://cwe.mitre.org/data/definitions/601.html"],
                "raw_evidence": f"Parameter: {param}\nReturned Location: {location}"
            })
            break

    evidence["tested_redirect_params"] = redirect_params
    return status, evidence, findings

async def run_check_cve_dependencies(
    target_url: str,
    hostname: str,
    port: int,
    context: Optional[Dict[str, Any]] = None
) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """Correlates detected server banners and frontend script versions against known CVEs."""
    findings = []
    evidence = {}
    status = "passed"
    allow_local = bool(context and context.get("allow_local"))

    resp = await safe_fetch(target_url, timeout=6.0, allow_local=allow_local)
    haystack = f"{str(resp.headers)} {resp.text[:50000]}".lower()

    matched_cves = []
    for pattern, comp_name, cve_id, description, sev in KNOWN_CVE_DATABASE:
        match = re.search(pattern, haystack)
        if match:
            matched_cves.append({
                "component": comp_name,
                "cve_id": cve_id,
                "match": match.group(0),
                "description": description,
                "severity": sev
            })
            if sev == "critical":
                status = "failed"
            elif status != "failed" and sev in ("high", "medium"):
                status = "warning"

            findings.append({
                "check_id": "CHK_VULN_CVE_DEP",
                "title": f"Known Vulnerability in Detected Dependency: {comp_name} ({cve_id})",
                "description": f"Detected software release '{match.group(0)}' corresponds to known vulnerability {cve_id}: {description}.",
                "severity": sev,
                "confidence": "probable",
                "impact": "Known CVE vulnerabilities have public exploit information and automated attack tools.",
                "likelihood": "medium",
                "affected_component": f"Dependency: {comp_name}",
                "remediation": f"Upgrade {comp_name} to the latest stable vendor security patch release.",
                "verification_steps": f"Review component release version in response: {match.group(0)}",
                "references": [f"https://nvd.nist.gov/vuln/detail/{cve_id}" if "CVE" in cve_id else "https://owasp.org/"],
                "raw_evidence": f"Matched pattern '{pattern}': {match.group(0)}"
            })

    evidence["matched_cves_count"] = len(matched_cves)
    evidence["matched_cves"] = matched_cves
    return status, evidence, findings
