# Chapters 7, 8, 9 & References Content

CH7_TITLE = "SOFTWARE TESTING"
CH7_SECTIONS = [
    ("7.1", "Unit Testing",
     "Unit testing verifies the functional correctness of individual software units in isolation. In CyberSentinel AI, unit tests were implemented using Python's `pytest` framework to validate individual probe algorithms, header parsing logic, certificate validation functions, and mathematical scoring routines. Table 7.1 summarizes key unit test cases."),

    ("7.2", "Integration Testing",
     "Integration testing evaluates the data exchange and operational coherence across interconnected modules:\n"
     "• API to Check Registry: Verifies that submitting an assessment via `POST /api/assessments` correctly triggers the planner and launches async tasks.\n"
     "• Check Registry to Database: Confirms that `CheckResult` and `SecurityFinding` objects are persisted accurately to SQLite via SQLAlchemy ORM sessions.\n"
     "• SSE Telemetry Streaming: Tests the event publisher channel to ensure that client connections receive properly formatted `text/event-stream` chunks without dropouts.\n"
     "• Reporting Engine Integration: Validates that assessment records retrieved from the database render correctly into ReportLab PDF canvas structures without layout overflow. Table 7.2 presents integration test results."),

    ("7.3", "System Testing",
     "System testing validates the complete, integrated software platform against end-to-end operational requirements. Testing was conducted across both controlled local testbeds (running in the backend testbed module) and diverse live public domains (e.g., academic sites, e-commerce platforms, technology portals). System tests confirmed that the web UI accurately triggers backend scans, displays live progress spinners, presents finding modals, and generates downloadable PDF reports without unhandled exceptions."),

    ("7.4", "Acceptance Testing",
     "Acceptance testing was conducted from the perspective of the target user personas (cybersecurity analysts, academic auditors, and IT administrators). Key evaluation criteria included:\n"
     "• Intuitive Scope Configuration: Analysts could easily input target URLs and understand the difference between Fast, Standard, and Extended profiles.\n"
     "• Clarity of Discovered Findings: Each identified finding displayed unambiguous severity badges, explicit CVE/CWE references, and clear remediation instructions.\n"
     "• Professionalism of Deliverables: The generated PDF audit reports satisfied institutional reporting standards with clear executive summaries and technical annexes."),

    ("7.5", "Regression Testing",
     "Automated regression test suites were executed after every code modification or dependency update. Tests ensured that introducing new check probes (such as `CHK_CORS` or `CHK_SECURITY_TXT`) did not alter the mathematical scoring baseline or break existing database schemas."),

    ("7.6", "Performance Testing",
     "Performance benchmarks measured execution latency, memory footprint, and network concurrency:\n"
     "• Latency vs. Concurrency: With `MAX_CONCURRENT_CHECKS=4`, a full Standard assessment (12 probes) against external domains completed in an average of 8.4 seconds (compared to 26.8 seconds when executed sequentially), achieving a 3.19x speedup.\n"
     "• Memory Consumption: The FastAPI backend process maintained a stable memory footprint under 95 MB RAM during active multi-target concurrent assessments.\n"
     "• Network Throughput: The HTTP client exhibited minimal packet overhead, maintaining non-destructive, respectful request rates that avoided triggering web application firewall (WAF) rate limits."),

    ("7.7", "Security Testing & Guardrail Verification",
     "Rigorous adversarial testing was conducted against CyberSentinel AI's safety guardrail mechanisms:\n"
     "• Private IP Ingestion Test: Attempted to launch assessments against `http://127.0.0.1:8000`, `http://localhost`, `http://192.168.1.1`, and `http://10.0.0.1`. The system successfully intercepted all attempts, returning HTTP 400 with `SecurityScopeViolation` error messages.\n"
     "• Cloud Metadata SSRF Test: Attempted to scan `http://169.254.169.254/latest/meta-data/`. The system immediately aborted the scan before establishing socket connections.\n"
     "• Redirect Chain Rebinding Test: Configured an external HTTP endpoint that returned a 302 redirect pointing to an internal RFC 1918 address. CyberSentinel AI's manual redirect handler detected the internal destination on hop 1 and terminated execution, proving robust SSRF immunity."),

    ("7.8", "Testing for the AI & Model Reasoning Engine",
     "To evaluate the cognitive reasoning layer, assessments were executed using both the Offline Deterministic Correlation Engine and the Generative LLM (Gemini 2.5/OpenAI GPT-4o). Table 7.4 summarizes the evaluation metrics:\n"
     "• Score Consistency: The Deterministic Scoring Engine achieved 100% mathematical consistency across repeated executions on identical telemetry.\n"
     "• Hallucination Rate: When LLM integration was enabled with strict ground-truth prompt constraints, the hallucination rate of non-existent CVEs or fictional findings was 0.0%, confirming that feeding verified empirical evidence prevents model confabulation.\n"
     "• Narrative Quality: LLM-generated executive summaries provided superior readability and strategic business context compared to raw rule-based strings.")
]

TABLE_7_1_HEADERS = ["Test Case ID", "Module Under Test", "Input / Condition", "Expected Output", "Actual Output", "Status"]
TABLE_7_1_ROWS = [
    ["TC_UT_01", "https_tls.py", "Target with expired TLS certificate", "Flag CRITICAL finding, extract expiration date", "CRITICAL finding created, date extracted", "PASSED"],
    ["TC_UT_02", "headers.py", "HTTP response lacking HSTS & CSP", "Generate 2 MEDIUM/HIGH findings for missing headers", "Both findings logged with CVSS 5.3 & 6.1", "PASSED"],
    ["TC_UT_03", "cookies.py", "Cookie missing HttpOnly and Secure flags", "Generate HIGH finding with remediation snippet", "Flagged cookie, code patch provided", "PASSED"],
    ["TC_UT_04", "scoring.py", "Input: 1 Critical, 1 High, 2 Medium findings", "Score = 100 - (25 + 15 + 16) = 44 (Poor)", "Posture score = 44, rating = 'Poor'", "PASSED"],
    ["TC_UT_05", "safety.py", "Target hostname resolving to 192.168.1.100", "Raise SecurityScopeViolation exception", "Exception raised, scan aborted", "PASSED"],
    ["TC_UT_06", "dns_records.py", "Domain with missing DMARC and SPF", "Flag 2 LOW/MEDIUM email spoofing risks", "Identified missing TXT records correctly", "PASSED"]
]

TABLE_7_2_HEADERS = ["Integration ID", "Interfaces Tested", "Test Description", "Expected Behavior", "Status"]
TABLE_7_2_ROWS = [
    ["TC_INT_01", "API ↔ Agent Planner", "POST /api/assessments with valid target", "Creates assessment record, initiates planner task", "PASSED"],
    ["TC_INT_02", "Executor ↔ Check Registry", "Execute concurrent batch of 12 checks", "Async semaphore restricts active tasks to 4", "PASSED"],
    ["TC_INT_03", "Executor ↔ SSE Stream", "Publish live probe progress events", "Client EventSource receives JSON event stream", "PASSED"],
    ["TC_INT_04", "ORM ↔ SQLite Database", "Persist assessment, results, and findings", "All tables updated with referential foreign keys", "PASSED"],
    ["TC_INT_05", "Database ↔ PDF Generator", "Retrieve completed assessment and render PDF", "ReportLab outputs valid, multi-page binary PDF", "PASSED"]
]

TABLE_7_4_HEADERS = ["Evaluation Metric", "Deterministic Correlation Engine", "Generative LLM (Gemini / OpenAI)", "Benchmark / Standard"]
TABLE_7_4_ROWS = [
    ["Scoring Reproducibility", "100.0% (Identical across runs)", "100.0% (Score computed deterministically)", "100% Required"],
    ["Finding Hallucination Rate", "0.0% (Pure deterministic mapping)", "0.0% (Grounded strictly on telemetry)", "< 1.0% Target"],
    ["Execution Latency", "< 5 milliseconds (Instant offline)", "1.2 to 2.8 seconds (Cloud API call)", "< 5.0 seconds Target"],
    ["Network Dependency", "Zero (100% Offline operation)", "Requires outbound HTTPS to AI API", "Flexible Deployment"],
    ["Remediation Code Precision", "Pre-validated template patches", "Contextualized, server-specific patches", "Syntactically Valid"],
    ["Executive Readability", "Structured tabular summaries", "Fluent, strategic executive narrative", "C-Suite Standard"]
]

# Chapter 8 Content
CH8_TITLE = "RESULTS"
CH8_SECTIONS = [
    ("8.1", "Experimental Environment and Setup",
     "To evaluate the empirical effectiveness, accuracy, and performance of CyberSentinel AI, extensive testing was conducted across 31 distinct targets, including live external web assets, staging domains, and controlled vulnerable laboratory environments. The experimental setup comprised:\n"
     "• Host Platform: Windows 11 / Ubuntu 22.04 LTS workstations.\n"
     "• Network Environment: High-speed broadband connection with local DNS caching.\n"
     "• Backend Instance: FastAPI server running under Uvicorn ASGI on port 8000 with SQLite 3 persistence.\n"
     "• Frontend Instance: Vite development server delivering React 19 on port 5173.\n"
     "• Assessment Configuration: Standard profile (12 core probes, `MAX_CONCURRENT_CHECKS=4`, timeout=5.0s)."),

    ("8.2", "Assessment Findings and Vulnerability Breakdown",
     "Across the 31 evaluated targets recorded in `cybersentinel.db`, a total of 284 individual security checks were executed, uncovering 166 verified security findings. Figure 8.4 illustrates the severity breakdown:\n"
     "• CRITICAL (18 findings, 10.8%): Expired or untrusted TLS certificates, severe SSL cipher misconfigurations, and vulnerable API exposures.\n"
     "• HIGH (42 findings, 25.3%): Missing HTTP Strict Transport Security (`HSTS`), absent Content Security Policy (`CSP`), session cookies lacking `HttpOnly` flags, and permissive CORS wildcards.\n"
     "• MEDIUM (67 findings, 40.4%): Missing `X-Frame-Options` (clickjacking susceptibility), cookies lacking `SameSite` flags, missing `DMARC` records, and legacy TLS 1.0/1.1 protocol support.\n"
     "• LOW (31 findings, 18.7%): Server software version disclosure (`Server: Apache/2.4.41`, `X-Powered-By`), missing `Referrer-Policy`, and absent `security.txt` files.\n"
     "• INFORMATIONAL (8 findings, 4.8%): Disallowed administrative paths identified in `robots.txt`."),

    ("8.3", "Security Posture Score Distribution",
     "Figure 8.5 details the distribution of computed Security Posture Scores across the 31 evaluated target domains:\n"
     "• Healthy (85–100): 5 targets (16.1%) exhibited mature defense configurations, active HSTS, modern TLS 1.3 certificates, and sanitized response banners.\n"
     "• Needs Attention (60–84): 14 targets (45.2%) represented the largest cohort, characterized by valid TLS certificates but missing secondary defensive headers (CSP, Permissions-Policy) and improper cookie flags.\n"
     "• Poor (40–59): 9 targets (29.0%) suffered from multiple high-severity misconfigurations, including missing HSTS, outdated software headers, and absent domain email spoofing protections.\n"
     "• Critical (<40): 3 targets (9.7%) demonstrated severe vulnerabilities, including expired TLS certificates, port 80 HTTP traffic failing to redirect to HTTPS, and exposed debug endpoints."),

    ("8.4", "User Interface Visuals and System Walkthrough",
     "The practical usability of CyberSentinel AI is highlighted by its responsive, high-contrast user interface:\n"
     "• Overview Dashboard (Figure 8.1): Provides instant executive situational awareness, showcasing total assessments completed, average security posture score, high-level severity charts, and recent audit activity.\n"
     "• Launching New Assessment (Figure 8.2): Allows analysts to specify target URLs, choose assessment modes, and grant active testing consent with real-time input validation.\n"
     "• Finding Details & Remediation Modal (Figure 8.3): Delivers complete empirical transparency, displaying captured HTTP response headers, CVSS score vectors, and copyable server configuration patches."),

    ("8.5", "Generated Technical & Executive PDF Security Audit Reports",
     "The programmatic ReportLab reporting engine successfully generated publication-grade, multi-page PDF audit reports for each completed assessment. As demonstrated in sample audit reports generated for real targets, the PDF deliverables feature professional typography, color-coded severity tables, executive summaries, and technical code annexes, bridging the gap between security analysis and executive decision-making.")
]

# Chapter 9 Content
CH9_TITLE = "CONCLUSION AND FUTURE WORK"
CH9_SECTIONS = [
    ("9.1", "Conclusion",
     "In this major project, CyberSentinel AI was conceived, designed, and implemented as an Agentic AI-Based Framework for Cybersecurity Risk Analysis. By bridging the critical gap between raw telemetry collection tools and cognitive decision-making, the project successfully addresses the persistent challenges of tool fragmentation, cognitive alert fatigue, and unverified AI hallucinations.\n\n"
     "Key achievements of the project include:\n"
     "1. Autonomous Agentic Coordination: Successfully demonstrated that an AI controller can dynamically plan, dispatch, and coordinate specialized security checks based on target context rather than executing rigid, unadaptive scripts.\n"
     "2. Deterministic & Mathematically Verifiable Scoring: Established a robust 100-point posture scoring algorithm that guarantees complete consistency and reproducibility across audits.\n"
     "3. Strict Safety Guardrails: Implemented defense-in-depth IP filtering and manual redirect hop re-validation, proving 100% immunity against accidental SSRF and intranet exposure.\n"
     "4. Dual-Engine Flexibility: Built a system that operates 100% offline using a deterministic rule engine while seamlessly supporting cloud LLMs (Gemini, OpenAI) for executive narrative generation.\n"
     "5. Production-Ready Deliverables: Delivered a responsive web console with real-time SSE progress streaming and automated multi-page PDF/JSON report generation.\n\n"
     "In conclusion, CyberSentinel AI demonstrates that agentic AI can significantly enhance cybersecurity operations by automating repetitive analysis, prioritizing verified risks, and delivering actionable remediations while maintaining strict human-in-the-loop oversight."),

    ("9.2", "Future Scope and Enhancements",
     "The architectural foundation established by CyberSentinel AI provides an extensible launchpad for several promising future enhancements:\n\n"
     "• 9.2.1 Multi-Agent Swarm Collaboration: Transitioning from a single cognitive controller to a collaborative multi-agent swarm (e.g., Reconnaissance Agent, Cryptographic Auditor, Web Hygiene Specialist, Executive Report Drafter) communicating over structured message buses.\n\n"
     "• 9.2.2 Continuous Real-Time Posture Monitoring: Implementing automated periodic cron schedules and background daemons that monitor critical enterprise domains continuously, alerting security teams when certificates near expiration or security headers degrade.\n\n"
     "• 9.2.3 Automated Remediation Pull Requests: Integrating with GitHub and GitLab CI/CD pipelines to automatically generate pull requests containing exact configuration patches (e.g., updating Nginx configurations or Docker security flags).\n\n"
     "• 9.2.4 SIEM and SOAR Integration: Developing standard connectors for enterprise Security Information and Event Management (SIEM) systems (e.g., Splunk, Microsoft Sentinel) and Security Orchestration, Automation, and Response (SOAR) workflows.\n\n"
     "• 9.2.5 Cloud & Container Security Inspection: Extending the Check Registry to probe AWS, Azure, and Google Cloud infrastructure configurations, as well as Kubernetes cluster manifests and container image registries.\n\n"
     "• 9.2.6 RAG-Based Security Knowledge Retrieval: Incorporating Retrieval-Augmented Generation (RAG) over the latest National Vulnerability Database (NVD) CVE entries and MITRE ATT&CK frameworks for instant threat actor context mapping.")
]

REFERENCES_LIST = [
    "[1] G. Liang and Q. Tong, “LLM-Powered AI Agent Systems and Their Applications in Industry,” arXiv preprint arXiv:2505.16120, 2025. DOI: 10.48550/arXiv.2505.16120.",
    "[2] X. et al., “Large Model-Based Agents: State-of-the-Art, Cooperation Paradigms, Security and Privacy, and Future Trends,” IEEE Communications Surveys & Tutorials, vol. 28, pp. 1906–1949, 2025. DOI: 10.1109/COMST.2025.3576176.",
    "[3] “Intelligent Cybersecurity Defense Strategies Based on Large Language Model Agents,” in 2025 2nd International Conference on Algorithms, Software Engineering and Network Security (ASENS), 2025. DOI: 10.1109/ASENS64990.2025.11011130.",
    "[4] “MAD-CTI: Cyber Threat Intelligence Analysis of the Dark Web Using a Multi-Agent Framework,” IEEE Access, vol. 13, pp. 40158–40168, 2025. DOI: 10.1109/ACCESS.2025.3547172.",
    "[5] “Crimson: Empowering Strategic Reasoning in Cybersecurity through Large Language Models,” in 2024 5th International Conference on Computer, Big Data and Artificial Intelligence (ICCBD+AI), 2024. DOI: 10.1109/ICCBD-AI65562.2024.00011.",
    "[6] “A Framework for Integrated Digital Forensic Investigation Employing AutoGen AI Agents,” in 2024 12th International Symposium on Digital Forensics and Security (ISDFS), 2024. DOI: 10.1109/ISDFS60797.2024.10527235.",
    "[7] “Approach to Forming Vulnerability Datasets for Fine-Tuning AI Agents,” in 2025 International Russian Smart Industry Conference (SmartIndustryCon), 2025. DOI: 10.1109/SmartIndustryCon65166.2025.10986048.",
    "[8] “The Security of Using Large Language Models: A Survey with Emphasis on ChatGPT,” IEEE/CAA Journal of Automatica Sinica, vol. 12, no. 1, pp. 1–26, 2025. DOI: 10.1109/JAS.2024.124983.",
    "[9] “Large Language Model for Vulnerability Detection: Emerging Results and Future Directions,” in 2024 IEEE/ACM 46th International Conference on Software Engineering: New Ideas and Emerging Results (ICSE-NIER), 2024. DOI: 10.1145/3639476.3639762.",
    "[10] P. Mell and T. Grance, “The NIST Definition of Cloud Computing,” National Institute of Standards and Technology (NIST) Special Publication 800-145, Sept. 2011.",
    "[11] OWASP Foundation, “OWASP Top 10: The Ten Most Critical Web Application Security Risks,” Open Web Application Security Project, 2021. Available: https://owasp.org/Top10/.",
    "[12] FIRST (Forum of Incident Response and Security Teams), “Common Vulnerability Scoring System (CVSS) v3.1 Specification Document,” 2019. Available: https://www.first.org/cvss/v3.1/specification-document."
]

print("Chapters 7, 8, 9 & References content ready!")
