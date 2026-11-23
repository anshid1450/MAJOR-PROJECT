import html
import urllib.parse
from typing import Dict, Any, List, Tuple, Optional
from backend.app.core.network import safe_fetch

SAFE_XSS_CANARY_TAG = "<cs_xss_probe_9381>"
SAFE_XSS_CANARY_ATTR = '"cs_attr_probe_9381"'

async def run_check_xss(
    target_url: str,
    hostname: str,
    port: int,
    context: Optional[Dict[str, Any]] = None
) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """
    Vulnerability Check: Cross-Site Scripting (XSS) Assessment
    CWE-79 | OWASP Top 10 A03:2021-Injection

    Safety & Methodology:
    1. Identifies input parameters in URL query or tests standard reflection parameters (q, search, keyword, name).
    2. Uses safe, non-executable unique canary tokens with tag delimiters (<cs_xss_probe_9381>).
    3. Analyzes response body to determine if canary tags are reflected without contextual HTML entity encoding (&lt;...&gt;).
    4. Evaluates Content-Security-Policy (CSP) script-src directives to assess defense-in-depth mitigation.
    5. Never executes harmful JavaScript, extracts cookies, or modifies persistent storage.
    """
    findings: List[Dict[str, Any]] = []
    evidence: Dict[str, Any] = {}
    status = "passed"
    allow_local = bool(context and context.get("allow_local"))

    parsed = urllib.parse.urlparse(target_url)
    existing_params = urllib.parse.parse_qs(parsed.query)

    # Determine candidate parameters
    candidate_params: Dict[str, str] = {}
    if existing_params:
        for k, v in existing_params.items():
            candidate_params[k] = v[0] if v else "test"
    else:
        candidate_params = {"q": "audit", "search": "test", "keyword": "probe"}

    base_endpoint = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
    tested_params_summary = []

    try:
        # Check baseline CSP header first
        baseline_resp = await safe_fetch(base_endpoint, timeout=6.0, allow_local=allow_local)
        csp_header = baseline_resp.headers.get("content-security-policy", "")
        has_strict_csp = bool(csp_header and ("script-src" in csp_header) and ("'unsafe-inline'" not in csp_header))

        evidence["csp_present"] = bool(csp_header)
        evidence["csp_mitigates_inline_scripts"] = has_strict_csp

        for param_name in list(candidate_params.keys())[:3]:
            # Test tag reflection with harmless canary
            test_params = dict(candidate_params)
            test_params[param_name] = SAFE_XSS_CANARY_TAG

            resp = await safe_fetch(base_endpoint, params=test_params, timeout=5.0, allow_local=allow_local)
            resp_body = resp.text

            is_raw_reflected = SAFE_XSS_CANARY_TAG in resp_body
            is_encoded_reflected = html.escape(SAFE_XSS_CANARY_TAG) in resp_body

            param_detail = {
                "parameter": param_name,
                "raw_tag_reflected": is_raw_reflected,
                "html_encoded_reflected": is_encoded_reflected,
                "status_code": resp.status_code
            }
            tested_params_summary.append(param_detail)

            if is_raw_reflected:
                # Find context snippet
                idx = resp_body.find(SAFE_XSS_CANARY_TAG)
                snippet_start = max(0, idx - 40)
                snippet_end = min(len(resp_body), idx + len(SAFE_XSS_CANARY_TAG) + 40)
                snippet = resp_body[snippet_start:snippet_end].strip()

                if not has_strict_csp:
                    status = "failed"
                    findings.append({
                        "check_id": "CHK_VULN_XSS",
                        "title": f"Reflected Cross-Site Scripting (XSS) in Parameter '{param_name}'",
                        "description": (
                            f"The endpoint at {base_endpoint} reflects user-supplied input from parameter '{param_name}' "
                            f"directly into HTML markup without proper contextual encoding. The canary tag "
                            f"'{SAFE_XSS_CANARY_TAG}' was rendered unencoded in the response body."
                        ),
                        "severity": "high",
                        "confidence": "confirmed",
                        "impact": (
                            "An attacker could craft a malicious link that executes arbitrary JavaScript in the victim's "
                            "browser session, enabling credential theft, session hijacking, or DOM manipulation."
                        ),
                        "likelihood": "high",
                        "affected_component": f"Query Parameter: {param_name} ({base_endpoint})",
                        "remediation": (
                            "Apply contextual output encoding (e.g. HTML entity encoding using html.escape() or template engine auto-escaping). "
                            "Deploy a robust Content-Security-Policy (CSP) that disallows 'unsafe-inline' script execution."
                        ),
                        "verification_steps": f"curl -s '{base_endpoint}?{param_name}={urllib.parse.quote(SAFE_XSS_CANARY_TAG)}' | grep '{SAFE_XSS_CANARY_TAG}'",
                        "references": [
                            "https://cwe.mitre.org/data/definitions/79.html",
                            "https://owasp.org/www-community/attacks/xss/",
                            "https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html"
                        ],
                        "raw_evidence": f"Reflected Unencoded Snippet: {snippet}"
                    })
                else:
                    if status != "failed":
                        status = "warning"
                    findings.append({
                        "check_id": "CHK_VULN_XSS",
                        "title": f"Unencoded Reflection in '{param_name}' (Mitigated by Strict CSP)",
                        "description": (
                            f"Input supplied to parameter '{param_name}' is reflected unencoded, but an active Content-Security-Policy "
                            f"header with script-src restriction reduces immediate exploitability."
                        ),
                        "severity": "medium",
                        "confidence": "probable",
                        "impact": "Defense-in-depth is compromised; any weakness in CSP or parser edge cases could re-enable script execution.",
                        "likelihood": "low",
                        "affected_component": f"Query Parameter: {param_name} ({base_endpoint})",
                        "remediation": "Implement server-side contextual output encoding rather than relying solely on client CSP defense.",
                        "verification_steps": f"curl -s '{base_endpoint}?{param_name}={urllib.parse.quote(SAFE_XSS_CANARY_TAG)}' | grep '{SAFE_XSS_CANARY_TAG}'",
                        "references": ["https://cwe.mitre.org/data/definitions/79.html"],
                        "raw_evidence": f"Reflected Snippet: {snippet}\nActive CSP: {csp_header}"
                    })

        evidence["parameters_evaluated"] = tested_params_summary
        evidence["vulnerabilities_found"] = len(findings)

    except Exception as e:
        status = "error"
        evidence["error"] = str(e)

    return status, evidence, findings
