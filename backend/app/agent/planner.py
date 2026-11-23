from typing import List, Dict, Any, Optional
from backend.app.agent.registry import APPROVED_CHECKS, ApprovedCheck, get_checks_for_profile

class AssessmentPlan:
    def __init__(
        self,
        target_url: str,
        hostname: str,
        profile: str,
        checks: List[ApprovedCheck],
        rationale: List[str],
        stages: Optional[List[Dict[str, Any]]] = None
    ):
        self.target_url = target_url
        self.hostname = hostname
        self.profile = profile
        self.checks = checks
        self.rationale = rationale
        self.stages = stages or []

    def to_dict(self) -> Dict[str, Any]:
        return {
            "target_url": self.target_url,
            "hostname": self.hostname,
            "profile": self.profile,
            "total_checks": len(self.checks),
            "checks": [chk.to_dict() for chk in self.checks],
            "rationale": self.rationale,
            "stages": self.stages
        }

def plan_assessment(
    target_url: str,
    hostname: str,
    profile: str,
    selected_categories: Optional[List[str]] = None,
    active_tests_approved: bool = False
) -> AssessmentPlan:
    """
    Constructs an adaptive, agentic assessment plan based on the target, profile,
    and security objectives. Provides transparent reasoning for every selected check.
    """
    selected_checks = get_checks_for_profile(profile, selected_categories)
    rationale = []

    rationale.append(f"Target Scope: Validated origin '{hostname}' is within authorized scope bounds.")
    rationale.append(f"Profile: '{profile.upper()}' configured ({len(selected_checks)} security probes planned).")

    if active_tests_approved:
        rationale.append("Active Probing: Explicit authorization confirmed for active non-destructive vulnerability probes (bounded SQLi, Auth rate-limiting, and XSS).")
    else:
        rationale.append("Passive/Safe Guardrail: Active high-impact tests will run in non-intrusive evaluation mode.")

    # Detailed agentic rationale
    check_ids = {c.check_id for c in selected_checks}

    if "CHK_NET_SERVICES" in check_ids:
        rationale.append("Reconnaissance: Scheduling network port and service banner discovery across approved ports.")

    if "CHK_HTTPS_AVAIL" in check_ids or "CHK_TLS_CERT" in check_ids:
        rationale.append("Transport Security: Scheduling TLS reachability, certificate validity, and cipher integrity checks.")

    if "CHK_SEC_HEADERS" in check_ids or "CHK_CSP_DEEP" in check_ids:
        rationale.append("Defensive Configuration: Auditing HTTP response headers (HSTS, CSP, X-Frame-Options) and script-src directives.")

    if "CHK_VULN_SQLI" in check_ids:
        rationale.append("Vulnerability Assessment: Scheduling non-destructive SQL Injection syntax checks against candidate query parameters.")

    if "CHK_VULN_XSS" in check_ids:
        rationale.append("Client-Side Injection: Scheduling safe alphanumeric canary reflection testing for Cross-Site Scripting (XSS).")

    if "CHK_VULN_CSRF" in check_ids:
        rationale.append("State-Changing Defenses: Inspecting HTML forms and cookie SameSite attributes for Cross-Site Request Forgery (CSRF).")

    if "CHK_VULN_TRAVERSAL" in check_ids:
        rationale.append("Filesystem Defense: Testing path parameters for directory traversal and inclusion error disclosure.")

    if "CHK_VULN_SSRF" in check_ids:
        rationale.append("Boundary Protection: Auditing candidate URL-fetching parameters under strict non-probing SSRF boundaries.")

    if "CHK_VULN_AUTH" in check_ids:
        rationale.append("Authentication Controls: Probing authentication endpoints for rate limiting, progressive delays, and lockout indicators.")

    if "CHK_VULN_API_SEC" in check_ids:
        rationale.append("API Surface: Probing public OpenAPI/Swagger schemas and GraphQL endpoints for unauthenticated route exposure.")

    if "CHK_VULN_DIR_LISTING" in check_ids or "CHK_VULN_EXPOSED_FILES" in check_ids:
        rationale.append("Information Disclosure: Auditing standard directories for index browsing and checking allowlisted sensitive configuration files.")

    if "CHK_VULN_CVE_DEP" in check_ids:
        rationale.append("Vulnerability Management: Correlating detected software versions and component banners against known CVE advisories.")

    if "CHK_RELIABILITY" in check_ids:
        rationale.append("Audit Integrity: Cross-referencing planned vs completed probes to establish final assessment confidence.")

    # Chained execution stages
    stages = [
        {"stage": "reconnaissance", "name": "Host & Service Discovery", "order": 1},
        {"stage": "transport_headers", "name": "Transport & Security Headers", "order": 2},
        {"stage": "web_vulnerabilities", "name": "Web Application Vulnerabilities", "order": 3},
        {"stage": "correlation_reporting", "name": "AI Correlation & Risk Scoring", "order": 4}
    ]

    return AssessmentPlan(
        target_url=target_url,
        hostname=hostname,
        profile=profile,
        checks=selected_checks,
        rationale=rationale,
        stages=stages
    )
