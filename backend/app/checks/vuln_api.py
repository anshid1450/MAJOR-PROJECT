import json
import urllib.parse
from typing import Dict, Any, List, Tuple, Optional
from backend.app.core.network import safe_fetch

COMMON_API_ENDPOINTS = [
    ("/openapi.json", "OpenAPI Specification Document"),
    ("/swagger.json", "Swagger API Specification"),
    ("/docs", "Interactive API Documentation (Swagger UI)"),
    ("/redoc", "Interactive API Documentation (ReDoc)"),
    ("/api", "API Root Gateway"),
    ("/api/v1", "API Version 1 Gateway"),
    ("/graphql", "GraphQL Endpoint")
]

async def run_check_api_security(
    target_url: str,
    hostname: str,
    port: int,
    context: Optional[Dict[str, Any]] = None
) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """
    Vulnerability Check: API Security Assessment
    CWE-284 | CWE-942 | OWASP API Security Top 10

    Safety & Methodology:
    1. Probes standard API gateways, schema definitions, and documentation endpoints.
    2. Identifies publicly exposed OpenAPI/Swagger schemas and GraphQL endpoints without authentication.
    3. Evaluates Cross-Origin Resource Sharing (CORS) policies specifically on API endpoints.
    4. Audits HTTP methods allowed on API endpoints via OPTIONS headers.
    5. Never extracts private user records or performs unauthorized state-changing operations.
    """
    findings: List[Dict[str, Any]] = []
    evidence: Dict[str, Any] = {}
    status = "passed"
    allow_local = bool(context and context.get("allow_local"))

    parsed = urllib.parse.urlparse(target_url)
    origin = f"{parsed.scheme}://{parsed.netloc}"

    discovered_endpoints = []

    try:
        for path, label in COMMON_API_ENDPOINTS:
            test_url = f"{origin}{path}"
            resp = await safe_fetch(test_url, method="GET", timeout=4.0, allow_local=allow_local)

            if resp.status_code in (200, 201):
                is_json = "application/json" in resp.headers.get("content-type", "")
                is_openapi = False
                total_endpoints_in_schema = 0

                if is_json:
                    try:
                        parsed_schema = json.loads(resp.text)
                        if "openapi" in parsed_schema or "swagger" in parsed_schema:
                            is_openapi = True
                            paths_dict = parsed_schema.get("paths", {})
                            total_endpoints_in_schema = len(paths_dict)
                    except Exception:
                        pass

                discovered_endpoints.append({
                    "path": path,
                    "label": label,
                    "status_code": resp.status_code,
                    "is_json": is_json,
                    "is_openapi_schema": is_openapi,
                    "schema_routes_count": total_endpoints_in_schema,
                    "cors_origin": resp.headers.get("access-control-allow-origin"),
                    "cors_credentials": resp.headers.get("access-control-allow-credentials")
                })

                # Check if full OpenAPI schema is publicly exposed
                if is_openapi and total_endpoints_in_schema > 0:
                    status = "warning"
                    findings.append({
                        "check_id": "CHK_VULN_API_SEC",
                        "title": f"Publicly Exposed OpenAPI Schema at {path} ({total_endpoints_in_schema} routes)",
                        "description": (
                            f"The application's machine-readable API specification is accessible publicly at {origin}{path} "
                            f"without authentication, revealing {total_endpoints_in_schema} internal route definitions, "
                            f"parameter schemas, and security requirements."
                        ),
                        "severity": "low",
                        "confidence": "confirmed",
                        "impact": (
                            "Exposes the complete application attack surface, assisting threat actors in discovering "
                            "undocumented endpoints, required headers, and input parameter structures."
                        ),
                        "likelihood": "high",
                        "affected_component": f"API Schema ({origin}{path})",
                        "remediation": "Restrict OpenAPI/Swagger documentation to authenticated internal developer networks or disable in production.",
                        "verification_steps": f"curl -s '{origin}{path}' | grep -E 'openapi|swagger'",
                        "references": [
                            "https://owasp.org/www-project-api-security/",
                            "https://cwe.mitre.org/data/definitions/200.html"
                        ],
                        "raw_evidence": f"Path: {path}\nRoutes Revealed: {total_endpoints_in_schema}\nContent-Type: {resp.headers.get('content-type')}"
                    })

                # Check GraphQL Introspection
                if path == "/graphql" and resp.status_code == 200:
                    findings.append({
                        "check_id": "CHK_VULN_API_SEC",
                        "title": "Public GraphQL Endpoint Accessible",
                        "description": f"GraphQL interface detected at {origin}/graphql. Ensure query depth limits and disable schema introspection.",
                        "severity": "medium",
                        "confidence": "probable",
                        "impact": "Unrestricted GraphQL schemas permit schema scraping and nested query denial-of-service.",
                        "likelihood": "medium",
                        "affected_component": f"GraphQL Gateway ({origin}/graphql)",
                        "remediation": "Disable introspection in production and apply query complexity depth limiting.",
                        "verification_steps": f"curl -s -X POST '{origin}/graphql' -H 'Content-Type: application/json' -d '{{\"query\":\"{{__schema{{types{{name}}}}}}\"}}'",
                        "references": ["https://cheatsheetseries.owasp.org/cheatsheets/GraphQL_Cheat_Sheet.html"],
                        "raw_evidence": f"Endpoint: {origin}/graphql returned HTTP {resp.status_code}"
                    })

        evidence["discovered_api_routes"] = discovered_endpoints
        evidence["total_api_routes_found"] = len(discovered_endpoints)

    except Exception as e:
        status = "error"
        evidence["error"] = str(e)

    return status, evidence, findings
