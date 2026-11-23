import re
import urllib.parse
from typing import Dict, Any, List, Tuple, Optional
from backend.app.core.network import safe_fetch

PATH_PARAMS = ["file", "path", "page", "doc", "folder", "view", "template", "include", "filename"]

TRAVERSAL_ERROR_SIGNATURES = [
    (r"failed to open stream:\s*no such file", "PHP File Inclusion Error"),
    (r"java\.io\.filenotfoundexception", "Java File System Exception"),
    (r"\[errno 2\] no such file or directory", "Python OS Path Error"),
    (r"the system cannot find the (path|file) specified", "Windows File System Error"),
    (r"directory traversal.*denied", "Traversal Denial Exception"),
    (r"open_basedir restriction in effect", "PHP open_basedir Restriction Trigger")
]

SAFE_TRAVERSAL_CANARY = "cs_traversal_probe_file_91823"
SAFE_TRAVERSAL_PROBES = [
    (f"....//....//{SAFE_TRAVERSAL_CANARY}", "Bounded double-dot slash probe"),
    (f"..\\..\\{SAFE_TRAVERSAL_CANARY}", "Bounded Windows backslash probe")
]

async def run_check_path_traversal(
    target_url: str,
    hostname: str,
    port: int,
    context: Optional[Dict[str, Any]] = None
) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """
    Vulnerability Check: Path Traversal Assessment
    CWE-22 | OWASP Top 10 A01:2021-Broken Access Control

    Safety & Methodology:
    1. Identifies endpoints and parameters that accept filenames or filesystem paths.
    2. Issues harmless, bounded non-existent path probes (never attempts to read /etc/passwd or win.ini).
    3. Evaluates responses for path normalization defects and file inclusion error signatures.
    4. Distinguishes confirmed path disclosure from unhandled error responses.
    5. Never downloads, extracts, or exposes sensitive system files.
    """
    findings: List[Dict[str, Any]] = []
    evidence: Dict[str, Any] = {}
    status = "passed"
    allow_local = bool(context and context.get("allow_local"))

    parsed = urllib.parse.urlparse(target_url)
    existing_params = urllib.parse.parse_qs(parsed.query)

    candidate_params: Dict[str, str] = {}
    if existing_params:
        for k, v in existing_params.items():
            if any(term in k.lower() for term in PATH_PARAMS):
                candidate_params[k] = v[0] if v else "index"
    if not candidate_params:
        # Default test candidates
        candidate_params = {"file": "index.html", "page": "home"}

    base_endpoint = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
    tested_params_summary = []

    try:
        baseline_resp = await safe_fetch(base_endpoint, params=candidate_params, timeout=5.0, allow_local=allow_local)
        baseline_status = baseline_resp.status_code

        for param_name, base_val in list(candidate_params.items())[:2]:
            param_confirmed = False
            param_suspected = False
            matched_signature = None
            observed_snippet = ""

            for probe_payload, probe_desc in SAFE_TRAVERSAL_PROBES:
                test_params = dict(candidate_params)
                test_params[param_name] = probe_payload

                resp = await safe_fetch(base_endpoint, params=test_params, timeout=5.0, allow_local=allow_local)
                body_lower = resp.text.lower()

                for pattern, sig_name in TRAVERSAL_ERROR_SIGNATURES:
                    match = re.search(pattern, body_lower)
                    if match:
                        param_confirmed = True
                        matched_signature = sig_name
                        start = max(0, match.start() - 30)
                        end = min(len(resp.text), match.end() + 70)
                        observed_snippet = resp.text[start:end].strip()
                        break

                if param_confirmed:
                    break

                # Check for 500 server error triggered exclusively by traversal tokens
                if resp.status_code >= 500 and baseline_status < 500:
                    param_suspected = True
                    observed_snippet = f"HTTP {resp.status_code} returned on traversal probe ({probe_desc})."

            tested_params_summary.append({
                "parameter": param_name,
                "confirmed": param_confirmed,
                "suspected": param_suspected,
                "matched_signature": matched_signature
            })

            if param_confirmed:
                status = "failed"
                findings.append({
                    "check_id": "CHK_VULN_TRAVERSAL",
                    "title": f"Path Traversal Vulnerability in Parameter '{param_name}'",
                    "description": (
                        f"The parameter '{param_name}' at {base_endpoint} passed unvalidated directory traversal sequences "
                        f"directly to the filesystem layer, exposing server path structure and triggering {matched_signature}."
                    ),
                    "severity": "critical",
                    "confidence": "confirmed",
                    "impact": (
                        "Attackers could read arbitrary sensitive files from the server filesystem, including configuration files, "
                        "source code, database credentials, or system logs."
                    ),
                    "likelihood": "high",
                    "affected_component": f"Path Parameter: {param_name} ({base_endpoint})",
                    "remediation": (
                        "Use an allowlist of permitted filenames. Resolve paths using canonical path normalization "
                        "(e.g. os.path.realpath in Python, Path.normalize() in Java) and verify that the target directory "
                        "starts with the intended root directory."
                    ),
                    "verification_steps": f"curl -s '{base_endpoint}?{param_name}=....//....//test' | grep -i 'file'",
                    "references": [
                        "https://cwe.mitre.org/data/definitions/22.html",
                        "https://owasp.org/www-community/attacks/Path_Traversal"
                    ],
                    "raw_evidence": f"Signature: {matched_signature}\nObserved Snippet: {observed_snippet}"
                })
            elif param_suspected:
                if status != "failed":
                    status = "warning"
                findings.append({
                    "check_id": "CHK_VULN_TRAVERSAL",
                    "title": f"Suspected Path Traversal Handling Issue in Parameter '{param_name}'",
                    "description": (
                        f"Supplying directory navigation characters to parameter '{param_name}' caused unhandled "
                        f"server errors (HTTP 500), suggesting improper path input validation."
                    ),
                    "severity": "medium",
                    "confidence": "suspected",
                    "impact": "Unsanitized path handling could allow unauthorized filesystem access if input validation is bypassed.",
                    "likelihood": "medium",
                    "affected_component": f"Path Parameter: {param_name} ({base_endpoint})",
                    "remediation": "Enforce strict alphanumeric filename validation and reject traversal characters ('..', '/', '\\').",
                    "verification_steps": f"curl -s -i '{base_endpoint}?{param_name}=....//....//test'",
                    "references": ["https://cwe.mitre.org/data/definitions/22.html"],
                    "raw_evidence": observed_snippet
                })

        evidence["parameters_evaluated"] = tested_params_summary
        evidence["vulnerabilities_found"] = len(findings)

    except Exception as e:
        status = "error"
        evidence["error"] = str(e)

    return status, evidence, findings
