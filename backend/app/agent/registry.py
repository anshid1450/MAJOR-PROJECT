from typing import Callable, Dict, Any, List, Optional
from backend.app.checks.https_tls import run_check_https_availability, run_check_tls_certificate, run_check_http_redirect
from backend.app.checks.headers import run_check_security_headers
from backend.app.checks.cookies import run_check_cookie_security
from backend.app.checks.dns_records import run_check_dns_records
from backend.app.checks.exposure import run_check_server_exposure, run_check_info_disclosure
from backend.app.checks.csp import run_check_csp_deep
from backend.app.checks.web_config import run_check_web_config, run_check_security_txt
from backend.app.checks.reliability import run_check_scan_reliability
from backend.app.checks.vuln_sqli import run_check_sqli
from backend.app.checks.vuln_auth import run_check_auth_protection
from backend.app.checks.vuln_xss import run_check_xss
from backend.app.checks.vuln_csrf import run_check_csrf
from backend.app.checks.vuln_traversal import run_check_path_traversal
from backend.app.checks.vuln_ssrf import run_check_ssrf
from backend.app.checks.vuln_api import run_check_api_security
from backend.app.checks.vuln_network_services import run_check_network_services
from backend.app.checks.vuln_web_hygiene import (
    run_check_dir_listing,
    run_check_exposed_files,
    run_check_http_methods,
    run_check_open_redirect,
    run_check_cve_dependencies
)

class ApprovedCheck:
    def __init__(
        self,
        check_id: str,
        name: str,
        description: str,
        category: str,
        profiles: List[str],
        timeout: float,
        runner: Callable,
        is_context_dependent: bool = False
    ):
        self.check_id = check_id
        self.name = name
        self.description = description
        self.category = category
        self.profiles = profiles # ['quick', 'standard', 'extended', 'vulnerability_full']
        self.timeout = timeout
        self.runner = runner
        self.is_context_dependent = is_context_dependent

    def to_dict(self) -> Dict[str, Any]:
        return {
            "check_id": self.check_id,
            "name": self.name,
            "description": self.description,
            "category": self.category,
            "profiles": self.profiles,
            "timeout_seconds": self.timeout
        }

APPROVED_CHECKS: Dict[str, ApprovedCheck] = {
    # 1. Transport Layer Security
    "CHK_HTTPS_AVAIL": ApprovedCheck(
        check_id="CHK_HTTPS_AVAIL",
        name="HTTPS Availability & Reachability",
        description="Verifies port 443 TLS connectivity, latency, and HTTP status codes.",
        category="Transport Layer Security",
        profiles=["quick", "standard", "extended", "vulnerability_full"],
        timeout=5.0,
        runner=run_check_https_availability
    ),
    "CHK_TLS_CERT": ApprovedCheck(
        check_id="CHK_TLS_CERT",
        name="TLS Certificate Validity & SAN Match",
        description="Inspects X.509 certificate validity dates, expiration window, CA issuer, and Subject Alternative Names.",
        category="Transport Layer Security",
        profiles=["quick", "standard", "extended", "vulnerability_full"],
        timeout=5.0,
        runner=run_check_tls_certificate
    ),
    "CHK_HTTP_REDIRECT": ApprovedCheck(
        check_id="CHK_HTTP_REDIRECT",
        name="HTTP-to-HTTPS Redirection Enforcement",
        description="Validates that unencrypted port 80 requests automatically redirect securely to HTTPS.",
        category="Network & Transport",
        profiles=["quick", "standard", "extended", "vulnerability_full"],
        timeout=4.0,
        runner=run_check_http_redirect
    ),
    # 2. HTTP Defense & Headers
    "CHK_SEC_HEADERS": ApprovedCheck(
        check_id="CHK_SEC_HEADERS",
        name="HTTP Security Response Headers",
        description="Audits critical browser defense headers including HSTS, CSP, X-Content-Type-Options, and X-Frame-Options.",
        category="HTTP Configuration",
        profiles=["quick", "standard", "extended", "vulnerability_full"],
        timeout=4.0,
        runner=run_check_security_headers
    ),
    "CHK_WEB_CONFIG": ApprovedCheck(
        check_id="CHK_WEB_CONFIG",
        name="Web Configuration & Cross-Origin Policies",
        description="Reviews Content-Type charset definitions, COOP/CORP policies, and caching directives.",
        category="HTTP Configuration",
        profiles=["quick", "standard", "extended", "vulnerability_full"],
        timeout=4.0,
        runner=run_check_web_config
    ),
    "CHK_VULN_HTTP_METHODS": ApprovedCheck(
        check_id="CHK_VULN_HTTP_METHODS",
        name="HTTP Methods & Verb Security Audit",
        description="Evaluates supported HTTP methods via OPTIONS; detects insecure TRACE, TRACK, or unrestricted PUT/DELETE.",
        category="HTTP Configuration",
        profiles=["quick", "standard", "extended", "vulnerability_full"],
        timeout=4.0,
        runner=run_check_http_methods,
        is_context_dependent=True
    ),
    # 3. Session & Domain Security
    "CHK_COOKIES": ApprovedCheck(
        check_id="CHK_COOKIES",
        name="Cookie Security Attributes (Secure, HttpOnly, SameSite)",
        description="Inspects Set-Cookie headers for Secure, HttpOnly, and SameSite defenses.",
        category="Session & Authentication",
        profiles=["standard", "extended", "vulnerability_full"],
        timeout=4.0,
        runner=run_check_cookie_security
    ),
    "CHK_DNS_CONFIG": ApprovedCheck(
        check_id="CHK_DNS_CONFIG",
        name="DNS Configuration, CAA, SPF & DMARC",
        description="Queries DNS resource records including A, AAAA, CAA issuance policies, MX, and SPF/DMARC anti-spoofing.",
        category="DNS & Domain Security",
        profiles=["standard", "extended", "vulnerability_full"],
        timeout=3.5,
        runner=run_check_dns_records
    ),
    # 4. Information Disclosure & Governance
    "CHK_SERVER_EXPOSURE": ApprovedCheck(
        check_id="CHK_SERVER_EXPOSURE",
        name="Server & Framework Banner Disclosure",
        description="Detects software and OS version disclosure in Server and X-Powered-By response headers.",
        category="Information Disclosure",
        profiles=["standard", "extended", "vulnerability_full"],
        timeout=4.0,
        runner=run_check_server_exposure
    ),
    "CHK_INFO_DISCLOSURE": ApprovedCheck(
        check_id="CHK_INFO_DISCLOSURE",
        name="Infrastructure Metadata & Debug Header Leakage",
        description="Scans response headers and homepage text for internal IP leaks and debug traces.",
        category="Information Disclosure",
        profiles=["extended", "vulnerability_full"],
        timeout=4.0,
        runner=run_check_info_disclosure
    ),
    "CHK_SECURITY_TXT": ApprovedCheck(
        check_id="CHK_SECURITY_TXT",
        name="RFC 9116 security.txt Disclosure Policy",
        description="Checks for standard /.well-known/security.txt vulnerability reporting channel.",
        category="Governance & Compliance",
        profiles=["standard", "extended", "vulnerability_full"],
        timeout=3.0,
        runner=run_check_security_txt
    ),
    "CHK_VULN_DIR_LISTING": ApprovedCheck(
        check_id="CHK_VULN_DIR_LISTING",
        name="Directory Listing & Index Browsing Exposure",
        description="Inspects standard application directories (/uploads/, /images/, /backup/) for enabled index listing.",
        category="Information Disclosure",
        profiles=["standard", "extended", "vulnerability_full"],
        timeout=4.0,
        runner=run_check_dir_listing,
        is_context_dependent=True
    ),
    "CHK_VULN_EXPOSED_FILES": ApprovedCheck(
        check_id="CHK_VULN_EXPOSED_FILES",
        name="Sensitive Files & Backup Configuration Probing",
        description="Audits allowlisted paths (/.env, /.git/HEAD, /backup.sql, /docker-compose.yml) for inadvertent exposure.",
        category="Information Disclosure",
        profiles=["standard", "extended", "vulnerability_full"],
        timeout=4.0,
        runner=run_check_exposed_files,
        is_context_dependent=True
    ),
    # 5. Client Defense & Injection
    "CHK_CSP_DEEP": ApprovedCheck(
        check_id="CHK_CSP_DEEP",
        name="Content Security Policy Directive Deep Analysis",
        description="Evaluates CSP syntax for unsafe-inline, unsafe-eval, wildcard hosts, and missing fallback directives.",
        category="Client-Side Defense",
        profiles=["extended", "vulnerability_full"],
        timeout=4.0,
        runner=run_check_csp_deep
    ),
    "CHK_VULN_XSS": ApprovedCheck(
        check_id="CHK_VULN_XSS",
        name="Reflected Cross-Site Scripting (XSS) Assessment",
        description="Tests candidate parameters with safe, non-executable canary tags to detect unencoded HTML reflection.",
        category="Web Application Vulnerabilities",
        profiles=["extended", "vulnerability_full"],
        timeout=5.0,
        runner=run_check_xss,
        is_context_dependent=True
    ),
    "CHK_VULN_CSRF": ApprovedCheck(
        check_id="CHK_VULN_CSRF",
        name="Cross-Site Request Forgery (CSRF) & CORS Defense",
        description="Inspects state-changing HTML forms for anti-CSRF synchronization tokens and audits cookie SameSite attributes.",
        category="Web Application Vulnerabilities",
        profiles=["standard", "extended", "vulnerability_full"],
        timeout=4.0,
        runner=run_check_csrf,
        is_context_dependent=True
    ),
    "CHK_VULN_SQLI": ApprovedCheck(
        check_id="CHK_VULN_SQLI",
        name="SQL Injection (SQLi) Vulnerability Assessment",
        description="Issues safe, non-destructive syntax probes against query parameters to detect database engine error signatures.",
        category="Web Application Vulnerabilities",
        profiles=["extended", "vulnerability_full"],
        timeout=6.0,
        runner=run_check_sqli,
        is_context_dependent=True
    ),
    "CHK_VULN_TRAVERSAL": ApprovedCheck(
        check_id="CHK_VULN_TRAVERSAL",
        name="Path Traversal & Local File Exposure Assessment",
        description="Tests path/file parameters with bounded traversal probes to detect file inclusion and directory leakage.",
        category="Web Application Vulnerabilities",
        profiles=["extended", "vulnerability_full"],
        timeout=5.0,
        runner=run_check_path_traversal,
        is_context_dependent=True
    ),
    "CHK_VULN_OPEN_REDIRECT": ApprovedCheck(
        check_id="CHK_VULN_OPEN_REDIRECT",
        name="Open Redirection Vulnerability Assessment",
        description="Evaluates navigation redirect parameters with safe destinations to prevent phishing vector exploitation.",
        category="Client-Side Defense",
        profiles=["extended", "vulnerability_full"],
        timeout=4.0,
        runner=run_check_open_redirect,
        is_context_dependent=True
    ),
    # 6. Authentication, API, SSRF & Network Services
    "CHK_VULN_AUTH": ApprovedCheck(
        check_id="CHK_VULN_AUTH",
        name="Authentication & Brute-Force Protection Assessment",
        description="Identifies login endpoints, audits RateLimit-* headers, and evaluates lockout/throttling defense.",
        category="Authentication & Authorization",
        profiles=["extended", "vulnerability_full"],
        timeout=5.0,
        runner=run_check_auth_protection,
        is_context_dependent=True
    ),
    "CHK_VULN_SSRF": ApprovedCheck(
        check_id="CHK_VULN_SSRF",
        name="Server-Side Request Forgery (SSRF) Boundary Check",
        description="Audits URL-fetching parameters without probing cloud metadata or private networks.",
        category="Network & Transport",
        profiles=["extended", "vulnerability_full"],
        timeout=5.0,
        runner=run_check_ssrf,
        is_context_dependent=True
    ),
    "CHK_VULN_API_SEC": ApprovedCheck(
        check_id="CHK_VULN_API_SEC",
        name="API Security & Schema Exposure Audit",
        description="Discovers public OpenAPI/Swagger schemas, GraphQL endpoints, and verifies unauthenticated API routes.",
        category="API Security",
        profiles=["standard", "extended", "vulnerability_full"],
        timeout=4.5,
        runner=run_check_api_security,
        is_context_dependent=True
    ),
    "CHK_NET_SERVICES": ApprovedCheck(
        check_id="CHK_NET_SERVICES",
        name="Network Reconnaissance & Service Port Assessment",
        description="Audits open ports (21-8443) using Nmap or socket fallback; maps detected service banners to advisories.",
        category="Network Reconnaissance",
        profiles=["extended", "vulnerability_full"],
        timeout=6.0,
        runner=run_check_network_services,
        is_context_dependent=True
    ),
    "CHK_VULN_CVE_DEP": ApprovedCheck(
        check_id="CHK_VULN_CVE_DEP",
        name="Known Component CVE & Dependency Correlation",
        description="Correlates detected server banners and library signatures against curated offline CVE advisories.",
        category="Vulnerability Management",
        profiles=["extended", "vulnerability_full"],
        timeout=4.0,
        runner=run_check_cve_dependencies,
        is_context_dependent=True
    ),
    # 7. Audit & Integrity
    "CHK_RELIABILITY": ApprovedCheck(
        check_id="CHK_RELIABILITY",
        name="Scan Coverage & Scope Integrity Verification",
        description="Synthesizes scan confidence metrics, verifies overall target responsiveness, and logs audit limitations.",
        category="Integrity & Audit",
        profiles=["quick", "standard", "extended", "vulnerability_full"],
        timeout=2.0,
        runner=run_check_scan_reliability,
        is_context_dependent=True
    ),
}

def get_checks_for_profile(profile: str, selected_categories: Optional[List[str]] = None) -> List[ApprovedCheck]:
    """Returns approved checks matching the requested profile and optional category filters."""
    prof = profile.lower()
    checks = [chk for chk in APPROVED_CHECKS.values() if prof in chk.profiles or prof == "vulnerability_full"]
    if selected_categories:
        checks = [chk for chk in checks if chk.category in selected_categories]
    return checks
