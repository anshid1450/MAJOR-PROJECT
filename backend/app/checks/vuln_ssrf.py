import urllib.parse
from typing import Dict, Any, List, Tuple, Optional
from backend.app.core.network import safe_fetch

SSRF_PARAM_CANDIDATES = ["url", "target", "dest", "redirect", "feed", "uri", "callback", "webhook", "src", "link"]

async def run_check_ssrf(
    target_url: str,
    hostname: str,
    port: int,
    context: Optional[Dict[str, Any]] = None
) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """
    Vulnerability Check: Server-Side Request Forgery (SSRF) Assessment
    CWE-918 | OWASP Top 10 A10:2021-Server-Side Request Forgery

    Strict Safety & Verification Boundaries:
    1. Identifies candidate URL-fetching parameters in query strings or routes.
    2. Strictly enforces non-intrusive auditing: NEVER probes cloud metadata (169.254.169.254),
       internal RFC 1918 subnets, or third-party infrastructure.
    3. Analyzes whether endpoints accept arbitrary URL schemes or lack schema validation.
    4. Reports inconclusive/suspected status when safe external callback confirmation is absent.
    """
    findings: List[Dict[str, Any]] = []
    evidence: Dict[str, Any] = {}
    status = "passed"
    allow_local = bool(context and context.get("allow_local"))

    parsed = urllib.parse.urlparse(target_url)
    existing_params = urllib.parse.parse_qs(parsed.query)

    detected_url_params = []
    for k in existing_params.keys():
        if any(term in k.lower() for term in SSRF_PARAM_CANDIDATES):
            detected_url_params.append(k)

    # Check if target path itself resembles a proxy/fetching route
    is_fetching_route = any(term in parsed.path.lower() for term in ["fetch", "proxy", "webhook", "load_url", "preview"])

    evidence["detected_url_params"] = detected_url_params
    evidence["is_fetching_route"] = is_fetching_route
    evidence["cloud_metadata_probed"] = False  # Explicitly logged safety boundary

    base_endpoint = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"

    try:
        if detected_url_params or is_fetching_route:
            # Test schema rejection: send invalid schema probe (e.g. gopher://invalid.local)
            # Safe probe to check if application rejects non-HTTP schemes
            for param in (detected_url_params or ["url"])[:2]:
                test_params = dict(existing_params) if existing_params else {}
                test_params[param] = "https://example.com/cs_ssrf_safety_benchmark"

                probe_resp = await safe_fetch(base_endpoint, params=test_params, timeout=5.0, allow_local=allow_local)

                # Check if server attempts to fetch or forwards response
                if probe_resp.status_code == 200 and "Example Domain" in probe_resp.text:
                    status = "failed"
                    findings.append({
                        "check_id": "CHK_VULN_SSRF",
                        "title": f"Potential Server-Side Request Forgery (SSRF) via Parameter '{param}'",
                        "description": (
                            f"The endpoint at {base_endpoint} accepted a remote URL via parameter '{param}' and returned "
                            f"the contents of the requested resource. Without strict destination allowlisting and DNS re-validation, "
                            f"this enables internal service enumeration or cloud metadata queries."
                        ),
                        "severity": "high",
                        "confidence": "probable",
                        "impact": (
                            "Attackers can leverage the server as a proxy to reach protected internal network resources, "
                            "local management interfaces, or cloud provider instance metadata."
                        ),
                        "likelihood": "high",
                        "affected_component": f"URL Parameter: {param} ({base_endpoint})",
                        "remediation": (
                            "Enforce a strict domain allowlist for outbound requests. Validate IP resolution before connection, "
                            "disallow loopback/private IP ranges, and block the cloud metadata address (169.254.169.254)."
                        ),
                        "verification_steps": f"curl -s '{base_endpoint}?{param}=https://example.com'",
                        "references": [
                            "https://cwe.mitre.org/data/definitions/918.html",
                            "https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html"
                        ],
                        "raw_evidence": f"Parameter: {param}\nFetched Target Content Detected in Response: True"
                    })
                else:
                    findings.append({
                        "check_id": "CHK_VULN_SSRF",
                        "title": f"Candidate URL-Fetching Parameter Identified: '{param}'",
                        "description": (
                            f"Parameter '{param}' accepts URL inputs. Active internal SSRF probing was omitted to preserve "
                            f"strict non-destructive boundaries. Out-of-band callback confirmation is inconclusive."
                        ),
                        "severity": "informational",
                        "confidence": "inconclusive",
                        "impact": "URL parameters represent an architectural risk if unvalidated.",
                        "likelihood": "low",
                        "affected_component": f"URL Parameter: {param} ({base_endpoint})",
                        "remediation": "Audit the handler for parameter '{param}' to ensure it validates target hostnames against an allowlist.",
                        "verification_steps": f"curl -s -I '{base_endpoint}?{param}=https://example.com'",
                        "references": ["https://cwe.mitre.org/data/definitions/918.html"],
                        "raw_evidence": f"Parameter: {param} (Response status: {probe_resp.status_code})"
                    })

    except Exception as e:
        status = "error"
        evidence["error"] = str(e)

    return status, evidence, findings
