# Chapter 6 Content: System Implementation

CH6_TITLE = "SYSTEM IMPLEMENTATION"
CH6_SECTIONS = [
    ("6.1", "Backend Architecture & Asynchronous Core",
     "The backend of CyberSentinel AI is developed using Python 3.12 and FastAPI, chosen for its native support for asynchronous concurrency (`async`/`await`), automatic OpenAPI specification generation, and high-throughput ASGI performance via Uvicorn. The backend adopts a layered modular structure:\n"
     "• `backend/app/main.py`: The ASGI application entry point configuring CORS middleware, lifespan events, and routing.\n"
     "• `backend/app/api/`: REST endpoints for assessment lifecycle management (`/api/assessments`), findings query, SSE stream (`/api/assessments/{id}/stream`), and testbed routes.\n"
     "• `backend/app/core/`: Configuration management (`config.py`), safe HTTP network transport (`network.py`), and SSRF security guardrails (`safety.py`).\n"
     "• `backend/app/agent/`: Cognitive orchestration logic, check registry, deterministic scoring engine, and LLM correlation connectors.\n"
     "• `backend/app/checks/`: Implementation of the 12 core non-destructive security inspection probes.\n"
     "• `backend/app/reporting/`: Programmatic PDF report generation via ReportLab and JSON export routines."),

    ("6.2", "Agentic Reasoning & Planning Engine",
     "The cognitive core is encapsulated in `backend/app/agent/planner.py` and `executor.py`. The planning process proceeds as follows:\n"
     "1. Goal Interpretation: When an assessment request is received, the planner inspects the target URI, resolves its hostname, and detects available transport schemes (HTTP/HTTPS).\n"
     "2. Scope Verification: The planner invokes `validate_target_safety()` from `safety.py` to ensure the target is public and authorized.\n"
     "3. Dynamic Plan Construction: Based on the selected profile (Fast: 5 probes; Standard: 12 probes; Extended: 16+ probes) and the analyst's consent for active probes, the planner constructs an ordered list of probe identifiers.\n"
     "4. Execution Coordination: The executor schedules probes on an `asyncio` task queue governed by an `asyncio.Semaphore(4)`. As probes yield results, findings are normalized and dispatched to the active SSE channel."),

    ("6.3", "Approved Check Registry & Core Probe Implementation",
     "The Check Registry (`backend/app/agent/registry.py`) defines a formal contract for all security inspection probes. Every probe inherits from `BaseCheck` and implements an asynchronous `run(target: TargetScope) -> CheckResult` method. Table 6.1 lists the 12 core security probes implemented in CyberSentinel AI."),

    ("6.3.1", "Transport Layer Security (TLS/SSL) Inspection",
     "Implemented in `backend/app/checks/https_tls.py`:\n"
     "• `CHK_HTTPS_AVAIL`: Validates port 443 reachability, establishes a TLS connection, measures handshake latency, and evaluates HTTP response codes.\n"
     "• `CHK_TLS_CERT`: Connects via Python's `ssl` module to extract the peer X.509 certificate. Using `cryptography.x509`, it computes remaining days until expiration, validates issuer CA trust, and verifies that the target hostname matches the Common Name (CN) or Subject Alternative Names (SANs)."),

    ("6.3.2", "HTTP Security Headers & Cookie Flags Evaluation",
     "Implemented in `backend/app/checks/headers.py` and `cookies.py`:\n"
     "• `CHK_SEC_HEADERS`: Issues an HTTP GET request with manual redirect tracking and inspects response headers against NIST and OWASP benchmarks: HTTP Strict Transport Security (`HSTS`), Content Security Policy (`CSP`), `X-Frame-Options` (clickjacking defense), `X-Content-Type-Options: nosniff` (MIME-sniffing defense), `Referrer-Policy`, and `Permissions-Policy`.\n"
     "• `CHK_COOKIE_FLAGS`: Analyzes all `Set-Cookie` directives in the HTTP response. It flags cookies missing `HttpOnly` (vulnerable to XSS theft), `Secure` (transmitted over plaintext HTTP), or `SameSite` (vulnerable to CSRF)."),

    ("6.3.3", "DNS Infrastructure Hygiene",
     "Implemented in `backend/app/checks/dns_records.py`:\n"
     "Uses `dnspython` to query public DNS resolvers for the target domain. It verifies the presence and syntax of Sender Policy Framework (`SPF`) TXT records, DomainKeys Identified Mail (`DKIM`), Domain-based Message Authentication (`DMARC`) policies, and Certificate Authority Authorization (`CAA`) records to ensure domain spoofing and rogue certificate issuance defenses."),

    ("6.3.4", "Server Technology Exposure & Web Hygiene",
     "Implemented in `backend/app/checks/exposure.py` and `web_config.py`:\n"
     "• `CHK_SERVER_EXPOSURE`: Identifies revealing response banners (e.g., `Server: Apache/2.4.41`, `X-Powered-By: PHP/7.4.3`) that leak underlying infrastructure details to potential attackers.\n"
     "• `CHK_SECURITY_TXT` & `CHK_ROBOTS_TXT`: Checks for standard security contact disclosures (`/.well-known/security.txt`) and inspects `robots.txt` for unintended directory disclosures."),

    ("6.4", "Safety Guardrails & Anti-SSRF Implementation",
     "The safety guardrail module (`backend/app/core/safety.py`) prevents misuse and protects internal networks. Figure 6.2 illustrates the Python implementation. Key defenses include:\n"
     "• IP Address Blacklisting: Uses Python's `ipaddress` module to evaluate all resolved IPv4 and IPv6 addresses against private subnets (RFC 1918), loopback ranges (127.0.0.0/8), link-local addresses (169.254.0.0/16), and cloud metadata endpoints (169.254.169.254).\n"
     "• Custom HTTP Transport with Hop-by-Hop Re-Validation: Rather than allowing `httpx` to follow redirects automatically, CyberSentinel AI manually intercepts 3xx redirect status codes. On each hop, it extracts the `Location` header, resolves the new hostname, validates it against the IP blacklist, and verifies that the maximum redirect hop limit (default: 5) is not exceeded."),

    ("6.5", "Frontend User Interface Implementation",
     "The user interface is implemented as a single-page application using React 19, TypeScript, and Tailwind CSS v4, built with Vite. Key components include:\n"
     "• Overview Dashboard (`Overview.tsx`): Displays aggregate statistics across historical audits, security posture rating cards, and interactive severity breakdown charts powered by Recharts.\n"
     "• Assessment Launcher (`NewAssessment.tsx`): Provides URL input, mode selection (Fast, Standard, Extended), active testing consent toggle, and instant validation feedback.\n"
     "• Live Telemetry Stream (`LiveProgressModal.tsx`): Subscribes to the backend SSE endpoint via the HTML5 `EventSource` API, rendering live probe logs, execution spinners, and real-time finding badges.\n"
     "• Finding & Remediation Modals (`FindingDetailModal.tsx`, `RemediationCodeModal.tsx`): Displays in-depth vulnerability evidence, CVSS v3.1 vector strings, and copyable remediation code patches (e.g., Nginx server configuration blocks, Apache `.htaccess` directives, and HTTP header rules)."),

    ("6.6", "Reporting & PDF Generation Engine",
     "The reporting subsystem (`backend/app/reporting/pdf_generator.py`) generates multi-page audit deliverables using pure-Python ReportLab. The PDF layout includes:\n"
     "• Executive Cover Page: Assessment metadata, target FQDN, timestamp, and visual Security Posture Score badge.\n"
     "• Executive Summary & Business Impact: LLM/deterministic synthesized narrative outlining risk profile and strategic priorities.\n"
     "• Findings Matrix Table: High-contrast, color-coded table cataloging all identified findings sorted by CVSS severity.\n"
     "• Technical Deep-Dives & Remediation Code: Detailed breakdown of each vulnerability, reproducing empirical evidence headers and exact code patches.\n"
     "• Standardized JSON Exporter: Generates machine-readable telemetry adhering to modern vulnerability schema standards.")
]

TABLE_6_1_HEADERS = ["Probe ID", "Probe Name", "Category", "Target Scope & Evidence Evaluated", "Severity Weight"]
TABLE_6_1_ROWS = [
    ["CHK_HTTPS_AVAIL", "HTTPS Availability", "Transport Security", "Port 443 reachability, TLS handshake, latency, HTTP status", "HIGH (if port 443 down)"],
    ["CHK_TLS_CERT", "TLS Certificate Validity", "Transport Security", "Expiration date, days remaining, CA trust chain, SAN match", "CRITICAL / HIGH"],
    ["CHK_HTTP_REDIRECT", "HTTP-to-HTTPS Redirection", "Network Transport", "Validates port 80 requests automatically upgrade to HTTPS", "MEDIUM"],
    ["CHK_SEC_HEADERS", "HTTP Security Headers", "Configuration", "HSTS, CSP, X-Frame-Options, X-Content-Type-Options, Referrer", "HIGH / MEDIUM"],
    ["CHK_COOKIE_FLAGS", "Cookie Security Flags", "Session Management", "Verifies HttpOnly, Secure, SameSite on all Set-Cookie directives", "HIGH / MEDIUM"],
    ["CHK_DNS_HYGIENE", "DNS Email & Domain Hygiene", "Domain Security", "Queries SPF, DMARC, DKIM, CAA, DNSSEC records", "MEDIUM / LOW"],
    ["CHK_SERVER_EXPOSURE", "Server Technology Disclosure", "Information Disclosure", "Detects Server, X-Powered-By, X-AspNet-Version response headers", "LOW"],
    ["CHK_SECURITY_TXT", "Security Contact Disclosure", "Security Hygiene", "Validates presence of /.well-known/security.txt contact file", "INFO / LOW"],
    ["CHK_ROBOTS_TXT", "Robots.txt Analysis", "Information Disclosure", "Parses robots.txt for disallowed sensitive administrative paths", "LOW"],
    ["CHK_CORS", "CORS Configuration", "Access Control", "Evaluates Access-Control-Allow-Origin: * on authenticated endpoints", "HIGH / MEDIUM"],
    ["CHK_VULN_SQLI", "SQL Injection Heuristic", "Application Security", "Non-destructive error-based SQL syntax response heuristics", "CRITICAL"],
    ["CHK_VULN_XSS", "Reflected XSS Heuristic", "Application Security", "Checks for unencoded reflection of benign input parameters", "HIGH"]
]

print("Chapter 6 content ready!")
