import re
import urllib.parse
from typing import Dict, Any, List, Tuple, Optional
from backend.app.core.network import safe_fetch

# Database error signatures for non-destructive detection
SQL_ERROR_PATTERNS = [
    # MySQL / MariaDB
    (r"you have an error in your sql syntax", "MySQL/MariaDB Syntax Error"),
    (r"warning:\s*mysql_", "PHP MySQL Driver Warning"),
    (r"valid mysql result", "MySQL Execution Indicator"),
    (r"check the manual that corresponds to your (mysql|mariadb) server", "MySQL Reference Error"),
    # PostgreSQL
    (r"postgresql.*error", "PostgreSQL Error"),
    (r"warning:\s*pg_", "PHP PostgreSQL Driver Warning"),
    (r"valid postgresql result", "PostgreSQL Execution Indicator"),
    (r"syntax error at or near", "PostgreSQL Syntax Error"),
    # SQLite
    (r"sqlite3\.operationalerror", "SQLite Operational Error"),
    (r"sqlite_error", "SQLite Native Error"),
    (r"unrecognized token:", "SQLite Token Error"),
    (r"near \".*\": syntax error", "SQLite Syntax Error"),
    # Microsoft SQL Server
    (r"driver.*sql[\-\_\ ]*server", "MSSQL Driver Error"),
    (r"ole db provider for odbc drivers", "OLE DB ODBC Error"),
    (r"unclosed quotation mark after the character string", "MSSQL Quotation Error"),
    # Oracle
    (r"ora-[0-9]{4,5}", "Oracle ORA Error Code"),
    (r"oracle error", "Oracle Error Message"),
    # Generic SQL / ORM
    (r"syntax error in query expression", "Generic SQL Syntax Error"),
    (r"unexpected end of sql command", "SQL Parser Error"),
    (r"django\.db\.utils\.(operationalerror|programmingerror)", "Django SQL Error"),
    (r"sqlalchemy\.exc\.(operationalerror|programmingerror)", "SQLAlchemy Exception")
]

SAFE_SQLI_PROBES = [
    ("'", "Single quote syntax break probe"),
    ("''", "Double single-quote balance check"),
    ("1' AND '1'='1", "Safe boolean tautology comparison probe"),
    ("1' AND '1'='2", "Safe boolean falsehood comparison probe")
]

async def run_check_sqli(
    target_url: str,
    hostname: str,
    port: int,
    context: Optional[Dict[str, Any]] = None
) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """
    Vulnerability Check: SQL Injection (SQLi) Assessment
    CWE-89 | OWASP Top 10 A03:2021-Injection
    
    Safe non-destructive probe methodology:
    1. Extracts candidate query parameters from target URL or evaluates standard audit parameters.
    2. Measures baseline response characteristics.
    3. Issues benign single-quote and boolean evaluation probes.
    4. Evaluates response bodies for standard database engine error signatures and differential status codes.
    5. Never dumps tables, extracts private records, or modifies state.
    """
    findings: List[Dict[str, Any]] = []
    evidence: Dict[str, Any] = {}
    status = "passed"
    allow_local = bool(context and context.get("allow_local"))

    parsed = urllib.parse.urlparse(target_url)
    existing_params = urllib.parse.parse_qs(parsed.query)

    # Determine candidate parameters to inspect
    candidate_params: Dict[str, str] = {}
    if existing_params:
        for k, v in existing_params.items():
            candidate_params[k] = v[0] if v else "1"
    else:
        # Standard input parameters commonly handled by database queries
        candidate_params = {"id": "1", "category": "test", "search": "audit"}

    # Base URL without query
    base_endpoint = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"

    tested_params_summary = []
    detected_vulnerabilities = []

    try:
        # 1. Establish baseline response
        baseline_resp = await safe_fetch(base_endpoint, params=candidate_params, timeout=6.0, allow_local=allow_local)
        baseline_status = baseline_resp.status_code
        baseline_len = len(baseline_resp.text)

        evidence["baseline"] = {
            "endpoint": base_endpoint,
            "status_code": baseline_status,
            "content_length": baseline_len,
            "params_evaluated": list(candidate_params.keys())
        }

        # 2. Iterate candidate parameters with safe non-destructive probes
        for param_name, param_base_val in list(candidate_params.items())[:3]:  # Bound to max 3 parameters for safety
            param_probe_log = []
            param_confirmed = False
            param_suspected = False
            matched_signature = None
            observed_snippet = ""

            for probe_payload, probe_desc in SAFE_SQLI_PROBES:
                test_params = dict(candidate_params)
                test_params[param_name] = f"{param_base_val}{probe_payload}"

                test_resp = await safe_fetch(base_endpoint, params=test_params, timeout=5.0, allow_local=allow_local)
                body_lower = test_resp.text.lower()

                param_probe_log.append({
                    "probe": probe_payload,
                    "status_code": test_resp.status_code,
                    "delta_len": len(test_resp.text) - baseline_len
                })

                # Search for known database engine error signatures
                for pattern, pattern_name in SQL_ERROR_PATTERNS:
                    match = re.search(pattern, body_lower)
                    if match:
                        param_confirmed = True
                        matched_signature = pattern_name
                        # Extract sanitized context snippet
                        start = max(0, match.start() - 30)
                        end = min(len(test_resp.text), match.end() + 70)
                        observed_snippet = test_resp.text[start:end].strip()
                        break

                if param_confirmed:
                    break

                # Check for differential 500 error on syntax break vs normal on balanced quote
                if probe_payload == "'" and test_resp.status_code >= 500 and baseline_status < 500:
                    param_suspected = True
                    observed_snippet = f"HTTP {test_resp.status_code} returned on single-quote syntax break, whereas baseline returned {baseline_status}."

            tested_params_summary.append({
                "parameter": param_name,
                "confirmed": param_confirmed,
                "suspected": param_suspected,
                "matched_signature": matched_signature,
                "probes": param_probe_log
            })

            if param_confirmed:
                status = "failed"
                findings.append({
                    "check_id": "CHK_VULN_SQLI",
                    "title": f"SQL Injection Vulnerability Detected in Parameter '{param_name}'",
                    "description": (
                        f"The application endpoint at {base_endpoint} improperly concatenates or fails to sanitize "
                        f"user input supplied via parameter '{param_name}', triggering a database engine syntax error "
                        f"({matched_signature})."
                    ),
                    "severity": "critical",
                    "confidence": "confirmed",
                    "impact": (
                        "An attacker could manipulate SQL query structure to bypass authentication, "
                        "access unauthorized confidential database tables, or compromise data integrity."
                    ),
                    "likelihood": "high",
                    "affected_component": f"Query Parameter: {param_name} ({base_endpoint})",
                    "remediation": (
                        "Use parameterized prepared statements (e.g. SQLAlchemy, parameterized PDO, PreparedStatement in Java) "
                        "for all database queries. Never construct raw SQL strings via variable interpolation or string concatenation."
                    ),
                    "verification_steps": f"curl -s '{base_endpoint}?{param_name}=1%27' | grep -i 'sql'",
                    "references": [
                        "https://owasp.org/www-community/attacks/SQL_Injection",
                        "https://cwe.mitre.org/data/definitions/89.html",
                        "https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html"
                    ],
                    "raw_evidence": f"Signature Match: {matched_signature}\nObserved Snippet: {observed_snippet}"
                })
            elif param_suspected:
                if status != "failed":
                    status = "warning"
                findings.append({
                    "check_id": "CHK_VULN_SQLI",
                    "title": f"Suspected SQL Injection Indicator in Parameter '{param_name}'",
                    "description": (
                        f"Supplying a SQL delimiter quote to parameter '{param_name}' triggered an internal server error "
                        f"(HTTP 500), while the baseline query completed successfully. While database error messages were suppressed, "
                        f"this unhandled server failure indicates potential input parsing vulnerabilities."
                    ),
                    "severity": "high",
                    "confidence": "suspected",
                    "impact": "Unhandled syntax exceptions may expose sensitive stack details or indicate unvalidated query construction.",
                    "likelihood": "medium",
                    "affected_component": f"Query Parameter: {param_name} ({base_endpoint})",
                    "remediation": "Validate parameter data types, implement robust exception handling, and verify prepared statement usage.",
                    "verification_steps": f"curl -s -i '{base_endpoint}?{param_name}=1%27'",
                    "references": [
                        "https://cwe.mitre.org/data/definitions/89.html",
                        "https://owasp.org/Top10/A03_2021-Injection/"
                    ],
                    "raw_evidence": observed_snippet
                })

        evidence["parameters_evaluated"] = tested_params_summary
        evidence["vulnerabilities_found"] = len(findings)

    except Exception as e:
        status = "error"
        evidence["error"] = str(e)

    return status, evidence, findings
