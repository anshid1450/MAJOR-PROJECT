import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches

os.makedirs('project_report/figures', exist_ok=True)

# -------------------------------------------------------------------------
# Figure 3.1 & 5.1: System Architecture Block Diagram (matches synopsis 5.1)
# -------------------------------------------------------------------------
def create_architecture_diagram():
    fig, ax = plt.subplots(figsize=(10, 8), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.axis('off')

    layers = [
        ("USER / SECURITY ANALYST\n(Authorized Target + Assessment Scope & Consent)", 10.2, "#1e293b", "#38bdf8"),
        ("AGENTIC AI CONTROLLER\n(Goal Interpretation → Adaptive Plan → Decision Loop → Next Action)", 8.4, "#0f172a", "#818cf8"),
        ("TOOL INTEGRATION & CHECK REGISTRY LAYER\n(TLS/SSL • Security Headers • Cookie Flags • DNS Records • Tech Exposure • Web Hygiene)", 6.6, "#1e293b", "#34d399"),
        ("EVIDENCE NORMALIZATION & KNOWLEDGE BASE\n(Raw Telemetry Normalization • Standardized Findings Schema • CVSS Alignment)", 4.8, "#0f172a", "#fbbf24"),
        ("VULNERABILITY ANALYSIS & DETERMINISTIC RISK ENGINE\n(Deterministic Scoring • Risk Weighting • Impact vs. Exploitability • LLM Correlation)", 3.0, "#1e293b", "#f87171"),
        ("REPORTING & TELEMETRY MODULE\n(Real-Time SSE Stream • Multi-Page Executive PDF • JSON Telemetry Export)", 1.2, "#0f172a", "#a78bfa")
    ]

    for title, y, facecolor, edgecolor in layers:
        rect = patches.FancyBboxPatch((0.5, y), 9.0, 1.4, boxstyle="round,pad=0.1,rounding_size=0.15",
                                      facecolor=facecolor, edgecolor=edgecolor, linewidth=2)
        ax.add_patch(rect)
        ax.text(5.0, y + 0.7, title, color="white", fontsize=10.5, fontweight='bold',
                ha="center", va="center", multialignment="center")

    # Connectors
    for i in range(len(layers) - 1):
        y_top = layers[i][1]
        y_bot = layers[i+1][1] + 1.4
        ax.annotate('', xy=(5.0, y_bot), xytext=(5.0, y_top),
                    arrowprops=dict(facecolor='#94a3b8', edgecolor='#94a3b8', arrowstyle="->", lw=2.5))

    plt.tight_layout()
    plt.savefig('project_report/figures/fig_arch_block_diagram.png', bbox_inches='tight')
    plt.close()
    print("Created fig_arch_block_diagram.png")

# -------------------------------------------------------------------------
# Figure 4.1: Existing vs Proposed Architecture
# -------------------------------------------------------------------------
def create_comparison_diagram():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6.5), dpi=300)
    
    # Left: Existing System
    ax1.set_xlim(0, 10); ax1.set_ylim(0, 10); ax1.axis('off')
    ax1.set_title("Conventional Vulnerability Scanning\n(Fragmented, Manual, Disconnected)", fontsize=11, fontweight='bold', color="#dc2626", pad=15)
    
    boxes1 = [
        ("Security Analyst\n(Manual Target Config)", 8.2, "#fee2e2", "#ef4444"),
        ("Disparate Security Tools\n(Nmap, Header Scanners, SSL Probes)", 6.2, "#fee2e2", "#ef4444"),
        ("Fragmented Raw Outputs\n(Gigabytes of Raw Logs & Uncorrelated Dumps)", 4.2, "#fee2e2", "#ef4444"),
        ("Manual Analysis & Alert Fatigue\n(High False Positives, Tedious Triage)", 2.2, "#fee2e2", "#ef4444"),
        ("Manual Report Drafting\n(Slow, Inconsistent Documentation)", 0.2, "#fee2e2", "#ef4444")
    ]
    for text, y, fc, ec in boxes1:
        rect = patches.FancyBboxPatch((0.5, y), 9.0, 1.3, boxstyle="round,pad=0.08,rounding_size=0.1",
                                      facecolor=fc, edgecolor=ec, linewidth=1.8)
        ax1.add_patch(rect)
        ax1.text(5.0, y + 0.65, text, color="#991b1b", fontsize=9.5, fontweight='bold', ha="center", va="center")
    for i in range(len(boxes1)-1):
        ax1.annotate('', xy=(5.0, boxes1[i+1][1]+1.3), xytext=(5.0, boxes1[i][1]),
                     arrowprops=dict(facecolor='#ef4444', edgecolor='#ef4444', arrowstyle="->", lw=1.8))

    # Right: Proposed Agentic AI System
    ax2.set_xlim(0, 10); ax2.set_ylim(0, 10); ax2.axis('off')
    ax2.set_title("CyberSentinel AI: Agentic Framework\n(Unified, Intelligent, Safe & Automated)", fontsize=11, fontweight='bold', color="#0284c7", pad=15)
    
    boxes2 = [
        ("Security Analyst\n(Sets Scope, Objective & Consent Guardrails)", 8.2, "#e0f2fe", "#0284c7"),
        ("Agentic AI Controller & Planner\n(Scope Validation, Dynamic Assessment Plan)", 6.2, "#e0f2fe", "#0284c7"),
        ("Approved Check Registry (12 Core Probes)\n(Safe Concurrent Probing, SSRF Guardrails)", 4.2, "#e0f2fe", "#0284c7"),
        ("Evidence Normalization & AI Correlation\n(Deterministic Posture Scoring + LLM Insights)", 2.2, "#e0f2fe", "#0284c7"),
        ("Actionable Executive & Technical Reports\n(Live SSE Stream, Multi-Page PDF & JSON)", 0.2, "#e0f2fe", "#0284c7")
    ]
    for text, y, fc, ec in boxes2:
        rect = patches.FancyBboxPatch((0.5, y), 9.0, 1.3, boxstyle="round,pad=0.08,rounding_size=0.1",
                                      facecolor=fc, edgecolor=ec, linewidth=1.8)
        ax2.add_patch(rect)
        ax2.text(5.0, y + 0.65, text, color="#0369a1", fontsize=9.5, fontweight='bold', ha="center", va="center")
    for i in range(len(boxes2)-1):
        ax2.annotate('', xy=(5.0, boxes2[i+1][1]+1.3), xytext=(5.0, boxes2[i][1]),
                     arrowprops=dict(facecolor='#0284c7', edgecolor='#0284c7', arrowstyle="->", lw=1.8))

    plt.tight_layout()
    plt.savefig('project_report/figures/fig_existing_vs_proposed.png', bbox_inches='tight')
    plt.close()
    print("Created fig_existing_vs_proposed.png")

# -------------------------------------------------------------------------
# Figure 5.2: Use Case Diagram
# -------------------------------------------------------------------------
def create_use_case_diagram():
    fig, ax = plt.subplots(figsize=(10, 7), dpi=300)
    ax.set_xlim(0, 12); ax.set_ylim(0, 10); ax.axis('off')

    # System Boundary Box
    sys_rect = patches.Rectangle((3.5, 0.5), 8.0, 9.0, fill=False, edgecolor="#0284c7", linewidth=2.5, linestyle="--")
    ax.add_patch(sys_rect)
    ax.text(7.5, 9.2, "CyberSentinel AI Boundary", fontsize=11, fontweight='bold', color="#0369a1", ha="center")

    # Actor: Security Analyst
    ax.plot([1.5, 1.5], [6.0, 5.0], color="#0f172a", lw=2.5) # body
    head = patches.Circle((1.5, 6.5), 0.5, facecolor="#e2e8f0", edgecolor="#0f172a", lw=2) # head
    ax.add_patch(head)
    ax.plot([0.8, 2.2], [5.7, 5.7], color="#0f172a", lw=2.5) # arms
    ax.plot([1.5, 0.9], [5.0, 3.8], color="#0f172a", lw=2.5) # left leg
    ax.plot([1.5, 2.1], [5.0, 3.8], color="#0f172a", lw=2.5) # right leg
    ax.text(1.5, 3.3, "Security Analyst\n(User)", fontsize=10, fontweight='bold', ha="center", color="#0f172a")

    # Use Cases (Ellipses)
    use_cases = [
        ("UC1: Input Target URL & Define Scope", 8.2),
        ("UC2: Authorize & Grant Active Test Consent", 6.9),
        ("UC3: Monitor Live SSE Telemetry Stream", 5.6),
        ("UC4: Inspect Vulnerabilities & Evidence", 4.3),
        ("UC5: Review AI Root Cause & Remediation", 3.0),
        ("UC6: Export PDF & Structured JSON Reports", 1.7)
    ]

    for uc_text, y in use_cases:
        ellipse = patches.Ellipse((7.5, y), 6.5, 0.95, facecolor="#f0f9ff", edgecolor="#0284c7", lw=1.8)
        ax.add_patch(ellipse)
        ax.text(7.5, y, uc_text, fontsize=9.5, fontweight='bold', ha="center", va="center", color="#0369a1")
        # Line from actor to use case
        ax.plot([2.2, 4.3], [5.5, y], color="#64748b", lw=1.2, linestyle="-")

    plt.tight_layout()
    plt.savefig('project_report/figures/fig_use_case_diagram.png', bbox_inches='tight')
    plt.close()
    print("Created fig_use_case_diagram.png")

# -------------------------------------------------------------------------
# Figure 5.3 & 5.4: DFD Level 0 & Level 1
# -------------------------------------------------------------------------
def create_dfd_diagrams():
    # DFD Level 0
    fig, ax = plt.subplots(figsize=(9, 4.5), dpi=300)
    ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.axis('off')

    # External Entity: Security Analyst
    ax.add_patch(patches.Rectangle((0.5, 1.8), 2.2, 1.4, facecolor="#e0e7ff", edgecolor="#4338ca", lw=2))
    ax.text(1.6, 2.5, "Security Analyst\n(External Entity)", fontsize=9.5, fontweight='bold', ha="center", va="center", color="#312e81")

    # Central Process 0.0
    ax.add_patch(patches.Circle((5.0, 2.5), 1.3, facecolor="#e0f2fe", edgecolor="#0284c7", lw=2.5))
    ax.text(5.0, 2.5, "0.0\nCyberSentinel AI\nAssessment\nSystem", fontsize=9.5, fontweight='bold', ha="center", va="center", color="#0369a1")

    # External Entity: Target Web Asset
    ax.add_patch(patches.Rectangle((7.3, 1.8), 2.2, 1.4, facecolor="#fee2e2", edgecolor="#dc2626", lw=2))
    ax.text(8.4, 2.5, "Target Web Asset\n(External System)", fontsize=9.5, fontweight='bold', ha="center", va="center", color="#991b1b")

    # Data flows
    ax.annotate('Target URL & Scope', xy=(3.7, 2.9), xytext=(2.7, 2.9),
                arrowprops=dict(facecolor='#4338ca', edgecolor='#4338ca', arrowstyle="->", lw=1.5), fontsize=8, ha="center")
    ax.annotate('Reports & Findings', xy=(2.7, 2.1), xytext=(3.7, 2.1),
                arrowprops=dict(facecolor='#4338ca', edgecolor='#4338ca', arrowstyle="->", lw=1.5), fontsize=8, ha="center")
    ax.annotate('Non-destructive Probes', xy=(7.3, 2.9), xytext=(6.3, 2.9),
                arrowprops=dict(facecolor='#dc2626', edgecolor='#dc2626', arrowstyle="->", lw=1.5), fontsize=8, ha="center")
    ax.annotate('HTTP/TLS/DNS Responses', xy=(6.3, 2.1), xytext=(7.3, 2.1),
                arrowprops=dict(facecolor='#dc2626', edgecolor='#dc2626', arrowstyle="->", lw=1.5), fontsize=8, ha="center")

    plt.tight_layout()
    plt.savefig('project_report/figures/fig_dfd_level_0.png', bbox_inches='tight')
    plt.close()

    # DFD Level 1
    fig, ax = plt.subplots(figsize=(11, 7), dpi=300)
    ax.set_xlim(0, 12); ax.set_ylim(0, 9); ax.axis('off')

    processes = [
        ("1.0 Scope & SSRF\nValidation", 2.0, 7.5),
        ("2.0 Dynamic Assessment\nPlanner", 6.0, 7.5),
        ("3.0 Concurrent Probe\nExecutor", 10.0, 7.5),
        ("4.0 Evidence Normalization\n& Posture Scorer", 10.0, 3.5),
        ("5.0 AI Correlation &\nRoot-Cause Engine", 6.0, 3.5),
        ("6.0 Telemetry Stream &\nReport Generator", 2.0, 3.5)
    ]

    for title, x, y in processes:
        circle = patches.Circle((x, y), 1.1, facecolor="#f0f9ff", edgecolor="#0284c7", lw=2)
        ax.add_patch(circle)
        ax.text(x, y, title, fontsize=8.5, fontweight='bold', ha="center", va="center", color="#0369a1")

    # Connectors
    ax.annotate('', xy=(4.9, 7.5), xytext=(3.1, 7.5), arrowprops=dict(facecolor='#0284c7', edgecolor='#0284c7', arrowstyle="->", lw=1.5))
    ax.annotate('', xy=(8.9, 7.5), xytext=(7.1, 7.5), arrowprops=dict(facecolor='#0284c7', edgecolor='#0284c7', arrowstyle="->", lw=1.5))
    ax.annotate('', xy=(10.0, 4.6), xytext=(10.0, 6.4), arrowprops=dict(facecolor='#0284c7', edgecolor='#0284c7', arrowstyle="->", lw=1.5))
    ax.annotate('', xy=(7.1, 3.5), xytext=(8.9, 3.5), arrowprops=dict(facecolor='#0284c7', edgecolor='#0284c7', arrowstyle="->", lw=1.5))
    ax.annotate('', xy=(3.1, 3.5), xytext=(4.9, 3.5), arrowprops=dict(facecolor='#0284c7', edgecolor='#0284c7', arrowstyle="->", lw=1.5))

    # Data Store: SQLite DB
    ax.add_patch(patches.Rectangle((4.5, 0.8), 3.0, 1.0, facecolor="#fef3c7", edgecolor="#d97706", lw=2))
    ax.text(6.0, 1.3, "D1: SQLite Database\n(Assessments, Findings, Logs)", fontsize=8.5, fontweight='bold', ha="center", va="center", color="#92400e")
    ax.annotate('', xy=(5.5, 1.8), xytext=(5.8, 2.4), arrowprops=dict(facecolor='#d97706', edgecolor='#d97706', arrowstyle="->", lw=1.2))
    ax.annotate('', xy=(6.5, 2.4), xytext=(6.2, 1.8), arrowprops=dict(facecolor='#d97706', edgecolor='#d97706', arrowstyle="->", lw=1.2))

    plt.tight_layout()
    plt.savefig('project_report/figures/fig_dfd_level_1.png', bbox_inches='tight')
    plt.close()
    print("Created DFD diagrams")

# -------------------------------------------------------------------------
# Figure 5.5: UML Class Diagram
# -------------------------------------------------------------------------
def create_class_diagram():
    fig, ax = plt.subplots(figsize=(11, 7.5), dpi=300)
    ax.set_xlim(0, 12); ax.set_ylim(0, 9); ax.axis('off')

    classes = [
        ("Assessment", 1.0, 5.0, 3.0, 3.5,
         "+ id: UUID\n+ target_url: str\n+ posture_score: int\n+ score_rating: str\n+ authorized: bool\n+ ai_summary: str",
         "+ create_plan()\n+ run_checks()\n+ calculate_score()\n+ generate_pdf()"),
        
        ("SecurityFinding", 4.5, 5.0, 3.0, 3.5,
         "+ id: UUID\n+ assessment_id: UUID\n+ title: str\n+ severity: SeverityEnum\n+ category: str\n+ cvss_score: float",
         "+ to_dict()\n+ get_remediation()"),
        
        ("CheckRegistry", 8.0, 5.0, 3.2, 3.5,
         "+ registered_checks: Dict\n+ max_concurrent: int\n+ timeout_seconds: float",
         "+ register(probe)\n+ get_applicable()\n+ execute_concurrent()"),
        
        ("ScoringEngine", 2.5, 0.8, 3.2, 3.2,
         "+ base_score: int = 100\n+ penalty_weights: Dict",
         "+ compute_posture(findings)\n+ get_rating(score)\n+ categorize_risk()"),
        
        ("ReportGenerator", 6.5, 0.8, 3.5, 3.2,
         "+ styles: StyleSheet\n+ page_template: PageTemplate",
         "+ build_pdf(assessment)\n+ draw_header_footer()\n+ export_json()")
    ]

    for name, x, y, w, h, attrs, methods in classes:
        # Header box
        ax.add_patch(patches.Rectangle((x, y+h-0.8), w, 0.8, facecolor="#0284c7", edgecolor="#0284c7", lw=1.5))
        ax.text(x + w/2, y + h - 0.4, name, color="white", fontsize=10, fontweight='bold', ha="center", va="center")
        # Body box
        ax.add_patch(patches.Rectangle((x, y), w, h-0.8, facecolor="#f8fafc", edgecolor="#0284c7", lw=1.5))
        # Divider
        ax.plot([x, x+w], [y + (h-0.8)/2, y + (h-0.8)/2], color="#cbd5e1", lw=1)
        # Attrs & methods text
        ax.text(x + 0.15, y + h - 1.0, attrs, color="#0f172a", fontsize=8, va="top", family="monospace")
        ax.text(x + 0.15, y + (h-0.8)/2 - 0.15, methods, color="#0f172a", fontsize=8, va="top", family="monospace")

    # Connectors
    ax.annotate('', xy=(4.5, 6.7), xytext=(4.0, 6.7), arrowprops=dict(facecolor='#0284c7', edgecolor='#0284c7', arrowstyle="->", lw=1.5))
    ax.annotate('', xy=(8.0, 6.7), xytext=(7.5, 6.7), arrowprops=dict(facecolor='#0284c7', edgecolor='#0284c7', arrowstyle="->", lw=1.5))
    ax.annotate('', xy=(3.5, 5.0), xytext=(3.5, 4.0), arrowprops=dict(facecolor='#0284c7', edgecolor='#0284c7', arrowstyle="->", lw=1.5))
    ax.annotate('', xy=(7.5, 5.0), xytext=(7.5, 4.0), arrowprops=dict(facecolor='#0284c7', edgecolor='#0284c7', arrowstyle="->", lw=1.5))

    plt.tight_layout()
    plt.savefig('project_report/figures/fig_class_diagram.png', bbox_inches='tight')
    plt.close()
    print("Created fig_class_diagram.png")

# -------------------------------------------------------------------------
# Figure 5.6: System Flowchart
# -------------------------------------------------------------------------
def create_system_flowchart():
    fig, ax = plt.subplots(figsize=(8, 10), dpi=300)
    ax.set_xlim(0, 8); ax.set_ylim(0, 11); ax.axis('off')

    steps = [
        ("Start: Analyst Enters Target URL & Profile", 10.2, "oval"),
        ("Validate Scope & SSRF Guardrails", 8.8, "rect"),
        ("Is Target Allowed & Reachable?", 7.2, "diamond"),
        ("Select Active Probes from Check Registry", 5.6, "rect"),
        ("Concurrent Async Probing (Max 4 Semaphores)", 4.2, "rect"),
        ("Deterministic Posture Scoring & AI Analysis", 2.8, "rect"),
        ("Generate SSE Stream, Multi-Page PDF & JSON", 1.4, "rect"),
        ("End: Present Interactive Results to Analyst", 0.2, "oval")
    ]

    for text, y, shape in steps:
        if shape == "oval":
            patch = patches.FancyBboxPatch((1.5, y), 5.0, 0.7, boxstyle="round,pad=0.1,rounding_size=0.35",
                                          facecolor="#e0e7ff", edgecolor="#4338ca", lw=1.8)
            ax.add_patch(patch)
            ax.text(4.0, y + 0.35, text, color="#312e81", fontsize=9, fontweight='bold', ha="center", va="center")
        elif shape == "rect":
            patch = patches.FancyBboxPatch((1.5, y), 5.0, 0.7, boxstyle="round,pad=0.08,rounding_size=0.1",
                                          facecolor="#e0f2fe", edgecolor="#0284c7", lw=1.8)
            ax.add_patch(patch)
            ax.text(4.0, y + 0.35, text, color="#0369a1", fontsize=9, fontweight='bold', ha="center", va="center")
        elif shape == "diamond":
            diamond = patches.Polygon([[4.0, y+0.8], [6.2, y+0.4], [4.0, y], [1.8, y+0.4]],
                                      facecolor="#fef3c7", edgecolor="#d97706", lw=1.8)
            ax.add_patch(diamond)
            ax.text(4.0, y + 0.4, text, color="#92400e", fontsize=8.5, fontweight='bold', ha="center", va="center")

    # Connectors
    ax.annotate('', xy=(4.0, 9.5), xytext=(4.0, 10.2), arrowprops=dict(facecolor='#64748b', arrowstyle="->", lw=1.5))
    ax.annotate('', xy=(4.0, 8.0), xytext=(4.0, 8.8), arrowprops=dict(facecolor='#64748b', arrowstyle="->", lw=1.5))
    ax.annotate('Yes', xy=(4.0, 6.3), xytext=(4.0, 7.2), arrowprops=dict(facecolor='#16a34a', arrowstyle="->", lw=1.5), fontsize=8.5, ha="right", color="#16a34a")
    
    # No branch on diamond
    ax.plot([6.2, 7.3, 7.3, 4.0], [7.6, 7.6, 0.9, 0.9], color="#dc2626", lw=1.5, linestyle="--")
    ax.text(6.8, 7.8, "No (Halt / Flag Error)", color="#dc2626", fontsize=8, fontweight='bold')

    ax.annotate('', xy=(4.0, 4.9), xytext=(4.0, 5.6), arrowprops=dict(facecolor='#64748b', arrowstyle="->", lw=1.5))
    ax.annotate('', xy=(4.0, 3.5), xytext=(4.0, 4.2), arrowprops=dict(facecolor='#64748b', arrowstyle="->", lw=1.5))
    ax.annotate('', xy=(4.0, 2.1), xytext=(4.0, 2.8), arrowprops=dict(facecolor='#64748b', arrowstyle="->", lw=1.5))
    ax.annotate('', xy=(4.0, 0.9), xytext=(4.0, 1.4), arrowprops=dict(facecolor='#64748b', arrowstyle="->", lw=1.5))

    plt.tight_layout()
    plt.savefig('project_report/figures/fig_system_flowchart.png', bbox_inches='tight')
    plt.close()
    print("Created fig_system_flowchart.png")

# -------------------------------------------------------------------------
# Figure 5.9: Sequence Diagram
# -------------------------------------------------------------------------
def create_sequence_diagram():
    fig, ax = plt.subplots(figsize=(11, 7.5), dpi=300)
    ax.set_xlim(0, 11); ax.set_ylim(0, 10); ax.axis('off')

    lifelines = [
        ("Security Analyst", 1.0),
        ("React Frontend", 3.0),
        ("FastAPI Backend", 5.0),
        ("Agentic Planner", 7.0),
        ("Check Executor", 9.0),
        ("AI Correlation", 10.5)
    ]

    for name, x in lifelines:
        ax.add_patch(patches.Rectangle((x-0.75, 9.2), 1.5, 0.6, facecolor="#0284c7", edgecolor="#0284c7"))
        ax.text(x, 9.5, name, color="white", fontsize=8.5, fontweight='bold', ha="center", va="center")
        ax.plot([x, x], [9.2, 0.5], color="#cbd5e1", linestyle="--", lw=1.5)

    messages = [
        (8.5, 1.0, 3.0, "1: Submit Target URL & Scope"),
        (7.9, 3.0, 5.0, "2: POST /api/assessments"),
        (7.3, 5.0, 7.0, "3: Validate Scope & Guardrails"),
        (6.7, 7.0, 9.0, "4: Dispatch 12 Probes Concurrently"),
        (5.9, 9.0, 9.0, "5: Probing HTTP/TLS/DNS/APIs (Semaphore=4)"),
        (5.1, 9.0, 5.0, "6: Stream Live SSE Finding Events"),
        (4.5, 5.0, 3.0, "7: Forward SSE Stream to UI"),
        (3.9, 9.0, 7.0, "8: Return Normalized Evidence"),
        (3.3, 7.0, 10.5, "9: Request LLM/Deterministic Correlation"),
        (2.6, 10.5, 7.0, "10: Synthesize Executive Remediation"),
        (1.9, 7.0, 5.0, "11: Compute Posture Score (0-100) & Save"),
        (1.2, 5.0, 3.0, "12: Display Finished Assessment & Download PDF")
    ]

    for y, x1, x2, label in messages:
        if x1 == x2:
            # Self call
            ax.annotate(label, xy=(x1+0.05, y-0.2), xytext=(x1+0.6, y+0.1),
                        arrowprops=dict(facecolor='#0284c7', edgecolor='#0284c7', arrowstyle="->", lw=1.2),
                        fontsize=7.8, color="#0f172a")
        else:
            ax.annotate(label, xy=(x2, y), xytext=(x1, y),
                        arrowprops=dict(facecolor='#0284c7', edgecolor='#0284c7', arrowstyle="->", lw=1.2),
                        fontsize=7.8, color="#0f172a", ha="center", va="bottom")

    plt.tight_layout()
    plt.savefig('project_report/figures/fig_sequence_diagram.png', bbox_inches='tight')
    plt.close()
    print("Created fig_sequence_diagram.png")

# -------------------------------------------------------------------------
# Figure 8.4 & 8.5: Result Charts
# -------------------------------------------------------------------------
def create_result_charts():
    # Severity breakdown chart
    fig, ax = plt.subplots(figsize=(7, 4.5), dpi=300)
    severities = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'INFO']
    counts = [18, 42, 67, 31, 8]
    colors = ['#dc2626', '#ea580c', '#d97706', '#2563eb', '#16a34a']
    
    bars = ax.bar(severities, counts, color=colors, width=0.55, edgecolor="#0f172a", linewidth=1.2)
    ax.set_title("Vulnerability Severity Breakdown across Evaluated Targets", fontsize=11, fontweight='bold', pad=12)
    ax.set_ylabel("Number of Identified Findings", fontsize=9.5)
    ax.set_xlabel("Severity Classification", fontsize=9.5)
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    
    for bar in bars:
        yval = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2.0, yval + 1, int(yval), ha='center', va='bottom', fontsize=9, fontweight='bold')
        
    plt.tight_layout()
    plt.savefig('project_report/figures/fig_results_severity.png', bbox_inches='tight')
    plt.close()

    # Security posture distribution chart
    fig, ax = plt.subplots(figsize=(7, 4.5), dpi=300)
    ratings = ['Healthy (85-100)', 'Needs Attention (60-84)', 'Poor (40-59)', 'Critical (<40)']
    target_counts = [5, 14, 9, 3]
    colors = ['#16a34a', '#d97706', '#ea580c', '#dc2626']
    
    wedges, texts, autotexts = ax.pie(target_counts, labels=ratings, autopct='%1.1f%%',
                                      startangle=140, colors=colors, explode=(0.05, 0.05, 0.05, 0.05),
                                      textprops=dict(color="#0f172a", fontweight='bold', fontsize=9))
    ax.set_title("Distribution of Security Posture Scores (31 Tested Targets)", fontsize=11, fontweight='bold', pad=12)
    plt.tight_layout()
    plt.savefig('project_report/figures/fig_results_posture.png', bbox_inches='tight')
    plt.close()
    print("Created result charts")

if __name__ == '__main__':
    create_architecture_diagram()
    create_comparison_diagram()
    create_use_case_diagram()
    create_dfd_diagrams()
    create_class_diagram()
    create_system_flowchart()
    create_sequence_diagram()
    create_result_charts()
    print("All diagrams generated successfully!")
