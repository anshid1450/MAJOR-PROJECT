# Chapters 3 and 4 Content

CH3_TITLE = "SYSTEM REQUIREMENT ANALYSIS AND SPECIFICATION"
CH3_SECTIONS = [
    ("3.1", "Functional Requirements",
     "The functional requirements define the core operational behaviors, input handling, automated reasoning processes, and report outputs enforced by CyberSentinel AI."),
    
    ("3.1.1", "Target Ingestion & Scope Definition",
     "The system must accept fully qualified domain names (FQDNs), uniform resource identifiers (URIs), or public IP addresses from an authenticated security analyst. The system must validate URL syntax, resolve target DNS records, extract canonical hostnames, and enforce explicit scope authorization before initiating any assessment activity."),

    ("3.1.2", "Bounded Automated Planning & Probe Selection",
     "The Agentic AI Controller must evaluate the target's high-level attributes (e.g., protocol scheme, open ports, web technology stack) and formulate an adaptive assessment plan. The planner must dynamically select a subset of approved security checks from the Check Registry tailored to the target profile (e.g., Fast, Standard, or Extended modes) while restricting active or high-impact checks unless explicit human authorization is granted."),

    ("3.1.3", "Concurrent Telemetry Collection",
     "The framework must execute security inspection probes concurrently using an asynchronous event loop governed by bounded semaphores (default concurrency limit = 4). Probes must collect empirical security telemetry across multiple vectors:\n"
     "• Transport Layer Security (TLS/SSL): Certificate validity, days until expiration, CA trust chain, Subject Alternative Names (SANs), cipher strength.\n"
     "• HTTP Security Headers: Evaluation of HSTS, CSP, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy, Cache-Control.\n"
     "• Cookie Security Attributes: Verification of HttpOnly, Secure, and SameSite flags on all set cookies.\n"
     "• DNS Hygiene: Parsing of SPF, DMARC, DKIM, CAA, and DNSSEC resource records.\n"
     "• Server Technology Exposure: Detection of identifying response banners (Server, X-Powered-By, X-AspNet-Version).\n"
     "• Web Application Configuration: Checking for security.txt, robots.txt disclosures, open directory listings, and CORS misconfigurations."),

    ("3.1.4", "Real-Time Telemetry Streaming",
     "The system must maintain an active Server-Sent Events (SSE) connection between the FastAPI backend and React frontend. As each probe initiates, executes, and normalizes findings, real-time progress events, status changes, and discovered vulnerabilities must be pushed to the analyst's browser without requiring polling."),

    ("3.1.5", "Evidence Normalization & Standardized Findings Schema",
     "Raw data returned from diverse probes (e.g., raw SSL socket structures, raw HTTP response dictionaries, DNS record lists) must be normalized into a unified, typed Finding schema adhering to CVSS v3.1 severity classifications (CRITICAL, HIGH, MEDIUM, LOW, INFO)."),

    ("3.1.6", "Deterministic Security Posture Scoring",
     "The system must compute a mathematically reproducible Security Posture Score on a scale from 0 to 100. The scoring engine starts from an ideal base score of 100 and applies weighted penalty deductions based on confirmed finding severities (Critical: -25, High: -15, Medium: -8, Low: -3). Numerical scores must map deterministically to qualitative ratings: Healthy (85–100), Needs Attention (60–84), Poor (40–59), and Critical (<40)."),

    ("3.1.7", "Dual-Engine AI Correlation & Reasoning",
     "The framework must provide dual correlation capabilities:\n"
     "• Deterministic Rule Engine: Operates 100% offline without requiring external API keys or network calls, correlating multi-vector findings and synthesizing structured remediation advice.\n"
     "• Generative LLM Integration: Optionally connects to Google Gemini (Gemini 2.5/3.0) or OpenAI (GPT-4o) via secure API keys to generate natural-language executive summaries, business impact evaluations, and strategic roadmaps based strictly on grounded empirical evidence."),

    ("3.1.8", "Automated Report Generation & Export",
     "The system must generate downloadable, production-grade audit deliverables, including multi-page PDF reports styled with executive summaries, visual score badges, tabular finding breakdowns, and code patches, as well as machine-readable JSON exports for SIEM integration."),

    ("3.2", "Non-Functional Requirements",
     "• Performance & Latency: The assessment engine must complete a Standard assessment (12 core checks) within 15 seconds against responsive target domains.\n"
     "• Bounded Concurrency: The execution loop must enforce a maximum concurrency limit (`MAX_CONCURRENT_CHECKS=4`) to prevent network flooding and target server resource exhaustion.\n"
     "• Reliability & Resilience: Every probe must enforce strict timeouts (default: 5.0 to 10.0 seconds). Network timeouts, connection resets, or SSL handshake failures must be caught gracefully without crashing the overall assessment pipeline.\n"
     "• Safety & Non-Destructive Integrity: All probes must adhere to non-destructive testing boundaries. No payload injection, exploit payload execution, denial-of-service stress testing, or database manipulation is permitted.\n"
     "• Usability & Visual Clarity: The web user interface must provide an intuitive, high-contrast dark cybersecurity dashboard with instant visibility into system status, severity charts, and remediation code modal views."),

    ("3.3", "Hardware Requirements",
     "CyberSentinel AI is designed with an optimized, lightweight asynchronous architecture, allowing it to run smoothly on standard workstation hardware or cloud virtual machines. Table 3.1 details the minimum and recommended hardware specifications."),

    ("3.4", "Software Requirements",
     "The software ecosystem combines modern, industry-standard languages, runtimes, and frameworks. Table 3.2 outlines the complete software environment."),

    ("3.5", "Security Requirements and Safety Guardrails",
     "Because security assessment tools interact directly with network infrastructure, CyberSentinel AI enforces strict security guardrails:\n"
     "1. Anti-SSRF Defense: The framework actively validates target hostnames and IP addresses against blocked address spaces before dispatching HTTP probes. It strictly prohibits scanning loopback addresses (127.0.0.0/8), RFC 1918 private subnets (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16), link-local subnets (169.254.0.0/16), and cloud metadata endpoints (169.254.169.254).\n"
     "2. Redirect Hop Re-Validation: Threat actors frequently configure DNS rebinding or redirect chains that bounce external scanners to internal intranet ports. CyberSentinel AI tracks every HTTP redirect hop manually, re-resolving DNS on each hop and aborting immediately if a redirect targets an internal IP.\n"
     "3. Explicit Human Consent: Active vulnerability tests that transmit probe payloads are disabled by default and require the analyst to explicitly check an authorization acknowledgment checkbox on the frontend UI.\n"
     "4. Comprehensive Audit Logging: All analyst actions, scope validation outcomes, probe dispatches, and error states are recorded immutably in an SQLite `audit_logs` table.")
]

TABLE_3_1_HEADERS = ["Component", "Minimum Requirement", "Recommended Specification"]
TABLE_3_1_ROWS = [
    ["Processor (CPU)", "Dual-Core x86_64 / ARM64 @ 2.0 GHz", "Quad-Core or Octa-Core Intel Core i5/i7/Apple Silicon @ 3.0+ GHz"],
    ["System Memory (RAM)", "4 GB DDR4", "8 GB to 16 GB DDR4/DDR5"],
    ["Storage Capacity", "2 GB available SSD storage", "10 GB NVMe SSD storage"],
    ["Network Interface", "Standard 10/100 Mbps Ethernet / Wi-Fi", "1 Gbps Broadband Connection with low DNS latency"],
    ["Display Resolution", "1366 x 768 pixels", "1920 x 1080 (Full HD) or higher resolution display"]
]

TABLE_3_2_HEADERS = ["Software Layer", "Technology / Framework", "Version", "Role in Architecture"]
TABLE_3_2_ROWS = [
    ["Operating System", "Microsoft Windows / Linux / macOS", "Windows 10/11, Ubuntu 22.04 LTS", "Host execution environment"],
    ["Backend Runtime", "Python", "3.12.x", "Core server and agent execution engine"],
    ["Web API Framework", "FastAPI + Uvicorn", "0.115+ / 0.32+", "High-performance async REST API & SSE provider"],
    ["HTTP Client Engine", "HTTPX (AsyncClient)", "0.27+", "Asynchronous HTTP/HTTPS probing with redirect hooks"],
    ["DNS / Crypto Libraries", "dnspython, cryptography", "2.6+, 43.0+", "DNS record parsing & X.509 certificate inspection"],
    ["Database & ORM", "SQLite 3 with SQLAlchemy", "2.0+", "Persistent storage for assessments, findings, and audit logs"],
    ["Reporting Engine", "ReportLab", "4.2+", "Pure-Python programmatic multi-page PDF generation"],
    ["Frontend Runtime", "Node.js & npm", "20.x+ / 10.x+", "JavaScript runtime and dependency manager"],
    ["Frontend Framework", "React 19 + TypeScript + Vite", "React 19.0, Vite 5.4+", "Modern reactive single-page user interface"],
    ["Styling Framework", "Tailwind CSS (Vanilla)", "v4.0+", "Responsive dark cybersecurity UI design system"],
    ["Visual Analytics", "Recharts & Lucide React", "2.13+, 0.450+", "Interactive data visualization and iconography"]
]

# Chapter 4 Content
CH4_TITLE = "SYSTEM ANALYSIS"
CH4_SECTIONS = [
    ("4.1", "Existing System Analysis",
     "To appreciate the innovations introduced by CyberSentinel AI, it is essential to analyze the architecture and operational workflows of conventional vulnerability assessment systems."),
    
    ("4.1.1", "Architectural Model of Traditional Vulnerability Scanners",
     "Conventional security scanners (such as Nessus, OpenVAS, Qualys, and standard port scanners like Nmap) adhere to a rigid, monolithic pipeline. A human administrator configures a target IP or subnet range and selects a predefined scan policy. The scanner iterates through a static sequence of tests: port discovery, banner grabbing, vulnerability signature matching, and raw result logging. Once initiated, the scanner cannot adapt its testing strategy based on emerging contextual discoveries; it blindly executes all tests defined in the selected profile."),

    ("4.1.2", "Tool Fragmentation & Disjoint Workflows",
     "In real-world security audits, a single tool rarely suffices. Security engineers routinely run Nmap for network reconnaissance, testssl.sh for cryptographic analysis, curl/Nikto for HTTP security header inspection, and bespoke Python scripts for DNS and cloud exposure checks. Each utility operates in isolation, emitting disparate log formats (raw terminal text, XML, JSON, or CSV). Correlating these fragmented outputs requires extensive manual effort and custom spreadsheet wrangling."),

    ("4.1.3", "Manual Interpretation & The Alert Fatigue Bottleneck",
     "Because conventional scanners prioritize exhaustive coverage over contextual intelligence, they produce hundreds of low-level notices. Security analysts suffer from severe alert fatigue, spending up to 70% of their auditing time filtering out benign informational alerts and false positives. More critically, traditional scanners do not explain how multiple minor weaknesses combine into a dangerous multi-stage attack chain (e.g., an outdated server header revealing an Apache version vulnerable to directory traversal, combined with missing cookie flags enabling session theft)."),

    ("4.1.4", "Destructive vs. Non-Destructive Trade-offs",
     "Many commercial vulnerability exploit suites (e.g., Metasploit, automated SQL injection tools) employ active, payload-heavy fuzzing techniques. When launched against live production web assets, these intrusive techniques can corrupt database tables, trigger unintended account lockouts, exhaust server memory, or crash critical web services."),

    ("4.1.5", "Limitations of Existing Systems (Summary)",
     "• Rigid, unadaptive scanning pipelines that fail to reason over intermediate telemetry.\n"
     "• Siloed tool ecosystems requiring tedious manual aggregation.\n"
     "• High false positive rates and cognitive alert fatigue.\n"
     "• Lack of built-in safety boundaries, exposing internal networks to accidental SSRF.\n"
     "• Absence of automated, executive-ready remediation documentation and actionable code patches."),

    ("4.2", "Proposed System: CyberSentinel AI Framework",
     "CyberSentinel AI re-architects vulnerability assessment around an Agentic AI controller that combines non-destructive empirical probing, deterministic scoring, and cognitive risk correlation."),

    ("4.2.1", "The CyberSentinel Agentic Philosophy",
     "Rather than attempting to replace proven cybersecurity probing techniques with an unpredictable black-box AI model, CyberSentinel AI positions AI as an intelligent coordination, reasoning, and synthesis layer. The human security analyst retains strategic control by defining scope and objectives, while the AI agent assumes responsibility for adaptive planning, concurrent execution, evidence normalization, and cross-vector correlation."),

    ("4.2.2", "Decoupled Intelligence and Controlled Execution",
     "CyberSentinel AI strictly enforces an architectural separation between the reasoning engine and the execution layer. The AI controller never executes raw, arbitrary shell commands or untrusted network packets. Instead, it interacts exclusively with an Approved Check Registry composed of 12 well-defined, non-destructive probe modules. Each probe adheres to strict interface contracts, timeouts, and error-handling protocols."),

    ("4.2.3", "Dual-Engine Correlation Architecture",
     "Recognizing the operational constraints of enterprise environments, CyberSentinel AI implements a dual-engine correlation model:\n"
     "• Offline Deterministic Core: Implements mathematical risk scoring (0–100 base score), CVSS v3.1 weighting, and algorithmic rule correlation without requiring internet connectivity or API keys.\n"
     "• Optional Generative LLM Integration: When enabled, grounded empirical evidence is packaged into a structured prompt context and passed to state-of-the-art LLMs (Gemini or OpenAI). The LLM synthesizes an executive summary, assesses business impact, and constructs a prioritized remediation roadmap without hallucinating non-existent findings."),

    ("4.2.4", "Built-In Defense-in-Depth Guardrails",
     "Safety is treated as a first-class architectural primitive. The framework validates all target hostnames against RFC 1918, loopback, and cloud metadata ranges, inspects each redirect hop, and restricts active testing to explicit human consent. These guardrails ensure that CyberSentinel AI can be deployed safely against production systems without operational risk."),

    ("4.2.5", "Advantages of the Proposed Framework",
     "Table 4.1 highlights the comparative advantages of the proposed CyberSentinel AI framework over conventional vulnerability scanners.")
]

TABLE_4_1_HEADERS = ["Evaluation Parameter", "Conventional Scanners (e.g., Nessus, OpenVAS)", "Proposed CyberSentinel AI Framework"]
TABLE_4_1_ROWS = [
    ["Architectural Paradigm", "Monolithic, rigid scanning sequence", "Autonomous Agentic AI Controller with dynamic planning"],
    ["Tool Integration", "Fragmented, proprietary output silos", "Unified Check Registry with standardized evidence normalization"],
    ["Workflow Adaptability", "Static policy execution from start to finish", "Adaptive execution loop that tailors probes to target context"],
    ["Risk Posture Scoring", "Subjective, unweighted finding counts", "Deterministic 100-point base score with CVSS-aligned penalties"],
    ["AI / Cognitive Reasoning", "None (Static regex signature matching)", "Dual-Engine: Deterministic rule engine + LLM correlation"],
    ["Operational Safety", "Prone to SSRF and accidental internal scans", "Strict IP guardrails (RFC 1918/metadata blocking) & redirect checks"],
    ["Human Oversight", "Manual post-scan analysis required", "Continuous human-in-the-loop consent & live SSE telemetry stream"],
    ["Remediation Support", "Generic text descriptions and CVE links", "Production-ready server config patches & remediation code modals"],
    ["Deliverables", "Static, voluminous raw text / HTML tables", "Live interactive web console, multi-page PDF & JSON exports"]
]

print("Chapters 3 & 4 content ready!")
