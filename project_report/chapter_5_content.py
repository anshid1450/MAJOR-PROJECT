# Chapter 5 Content: System Design

CH5_TITLE = "SYSTEM DESIGN"
CH5_SECTIONS = [
    ("5.1", "Architecture Design",
     "CyberSentinel AI is architected as a modular, six-layer system designed to decouple high-level cognitive planning from low-level network execution while enforcing deterministic safety boundaries. Figure 5.1 illustrates the complete system architecture block diagram.\n\n"
     "1. Layer 1: User / Security Analyst Interface: The entry point for human operators, providing an intuitive, high-contrast web dashboard built with React 19 and Tailwind CSS. The analyst specifies the target URL, selects the assessment profile (Fast, Standard, or Extended), configures concurrency parameters, and grants explicit active testing authorization.\n\n"
     "2. Layer 2: Agentic AI Controller & Planner: The cognitive orchestration engine. It validates input syntax, parses target domains, evaluates scope guardrails, and formulates an adaptive execution plan. Rather than executing a rigid scan, it selects relevant probes and coordinates the execution loop.\n\n"
     "3. Layer 3: Tool Integration & Check Registry: A controlled execution harness hosting 12 core non-destructive security probes. All network interactions are governed by an asynchronous semaphore (`MAX_CONCURRENT_CHECKS=4`) and executed through custom `httpx.AsyncClient` instances that enforce strict timeout and redirect policies.\n\n"
     "4. Layer 4: Evidence Normalization & Knowledge Base: Disparate outputs from HTTP probes, cryptographic handshakes, and DNS queries are normalized into typed `CheckResult` and `Finding` schemas. Telemetry is enriched with CVSS v3.1 severity metrics and standardized remediation guidance.\n\n"
     "5. Layer 5: Vulnerability Analysis & Deterministic Scoring Engine: Implements the mathematical scoring algorithm, calculating the 100-point security posture rating and triggering dual-engine correlation (deterministic rule engine or LLM reasoning).\n\n"
     "6. Layer 6: Reporting & Telemetry Module: Emits real-time Server-Sent Events (SSE) to update the frontend dashboard asynchronously, persists audit records in SQLite, and generates downloadable multi-page PDF reports and structured JSON exports."),

    ("5.2", "Use Case Diagram",
     "The interactions between the human security analyst and the CyberSentinel AI platform are modeled using the Unified Modeling Language (UML) Use Case diagram shown in Figure 5.2.\n\n"
     "• Actor: Security Analyst (Primary user responsible for scoping, monitoring, and acting upon security audits).\n"
     "• Core Use Cases:\n"
     "  - UC1: Input Target URL & Define Scope (Analyst provides FQDN/URL and specifies assessment mode).\n"
     "  - UC2: Authorize & Grant Active Test Consent (Analyst explicitly opts into active probes via UI checkbox).\n"
     "  - UC3: Monitor Live SSE Telemetry Stream (Analyst observes real-time probe progress, live logs, and discoveries).\n"
     "  - UC4: Inspect Discovered Vulnerabilities & Evidence (Analyst reviews normalized findings, CVSS scores, and raw HTTP evidence).\n"
     "  - UC5: Review AI Root Cause & Remediation Code (Analyst views synthesized executive summaries and copyable Nginx/Apache patches).\n"
     "  - UC6: Export PDF & Structured JSON Reports (Analyst downloads publication-grade audit deliverables)."),

    ("5.3", "Data Flow Diagrams",
     "Data Flow Diagrams (DFDs) model the movement, transformation, and storage of data across the CyberSentinel AI system."),

    ("5.3.1", "DFD Level 0: Context Diagram",
     "Figure 5.3 illustrates the Level 0 Context Diagram. The system is represented as a single high-level process (0.0 CyberSentinel AI Assessment System) interacting with two primary external entities: the Security Analyst and the Target Web Asset. The analyst provides the target URL, scope parameters, and authorization credentials, receiving back live telemetry events, executive audit summaries, and downloadable PDF reports. In turn, the system issues non-destructive HTTP/TLS/DNS probes to the target asset and receives raw protocol telemetry."),

    ("5.3.2", "DFD Level 1: Functional Decomposition",
     "Figure 5.4 provides the Level 1 DFD, decomposing the system into six constituent processes and an authoritative data store:\n"
     "• Process 1.0 (Scope & SSRF Validation): Resolves target hostname IP addresses and validates against private/loopback/cloud metadata blacklists.\n"
     "• Process 2.0 (Dynamic Assessment Planner): Evaluates target profile and selects approved probes from the Check Registry.\n"
     "• Process 3.0 (Concurrent Probe Executor): Manages asynchronous execution across network sockets under bounded concurrency.\n"
     "• Process 4.0 (Evidence Normalization & Posture Scorer): Normalizes raw responses and computes the 100-point posture score.\n"
     "• Process 5.0 (AI Correlation & Root-Cause Engine): Synthesizes multi-vector insights using deterministic rules or LLM prompts.\n"
     "• Process 6.0 (Telemetry Stream & Report Generator): Streams SSE packets to the client and renders multi-page PDF documents.\n"
     "• Data Store D1 (SQLite Database): Persists assessments, check results, normalized findings, and immutable audit logs."),

    ("5.4", "UML Class Diagram",
     "Figure 5.5 presents the object-oriented structure of CyberSentinel AI. Key classes include:\n"
     "• `Assessment`: The root aggregate root representing a security audit session (ID, target URL, posture score, rating, status, timestamps).\n"
     "• `SecurityFinding`: Represents a confirmed vulnerability (ID, title, severity enum, category, CVSS score, evidence dictionary, remediation steps).\n"
     "• `CheckRegistry`: The registry managing probe instances, concurrency semaphores, and dispatch logic.\n"
     "• `ScoringEngine`: Encapsulates the mathematical scoring algorithm, penalty weights, and qualitative rating boundaries.\n"
     "• `ReportGenerator`: Encapsulates ReportLab canvas styling, multi-page flowable construction, and JSON export utilities."),

    ("5.5", "System Flowcharts",
     "Flowcharts illustrate the procedural logic and decision branches across the lifecycle of an assessment."),

    ("5.5.1", "End-to-End System Flowchart",
     "Figure 5.6 details the end-to-end procedural workflow from target ingestion to report delivery, illustrating the conditional branches governing scope verification, probe dispatching, scoring, and output generation."),

    ("5.5.2", "Flowchart of Scope Validation & SSRF Guardrail Subsystem",
     "The safety subsystem follows a rigorous validation procedure: upon receiving a target URL, it parses the hostname, performs DNS resolution, checks each resolved IP against the CIDR blocks of RFC 1918, 127.0.0.0/8, and 169.254.0.0/16. If any IP violates policy, the assessment is terminated immediately with a security exception."),

    ("5.5.3", "Flowchart of Concurrent Check Execution & SSE Telemetry Subsystem",
     "The execution subsystem initializes an asyncio event loop, creates an `asyncio.Semaphore(4)`, and dispatches all selected probes. As each probe completes, it normalizes its output into a standardized finding, updates the SQLite database, and pushes a real-time event to the active SSE channel."),

    ("5.6", "UML Sequence Diagram",
     "Figure 5.7 (Sequence Diagram) captures the chronological sequence of messages and data exchanges among system entities during an assessment execution: Security Analyst, React Frontend, FastAPI Backend, Agentic Planner, Check Executor, and the AI Correlation Engine.")
]

print("Chapter 5 content ready!")
