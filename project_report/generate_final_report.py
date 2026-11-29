import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

from report_helpers import (
    set_cell_background, set_cell_margins, add_styled_paragraph,
    add_chapter_heading, add_section_heading, add_subsection_heading,
    add_figure_with_caption, add_bullet_point, add_table_data
)
import chapter_1_content as ch1
import chapter_2_content as ch2
import chapter_3_4_content as ch34
import chapter_5_content as ch5
import chapter_6_content as ch6
import chapter_7_8_9_content as ch789

TEMPLATE_PATH = 'project_report/Template_PROJECT_GROUP_REPORT.docx'
OUTPUT_PATH = 'project_report/PROJECT_REPORT_AN_AGENTIC_AI_BASED_FRAMEWORK_FOR_CYBERSECURITY_RISK_ANALYSIS.docx'
FIG_DIR = 'project_report/figures'

def replace_text_in_paragraph(p, search_text, replace_text):
    if search_text in p.text:
        # If simple run match
        for r in p.runs:
            if search_text in r.text:
                r.text = r.text.replace(search_text, replace_text)
                return True
        # If spread across runs
        full_text = p.text.replace(search_text, replace_text)
        p.text = full_text
        return True
    return False

def build_report():
    print(f"Loading template from {TEMPLATE_PATH}...")
    doc = docx.Document(TEMPLATE_PATH)

    # -------------------------------------------------------------
    # 1. Update Title Page
    # -------------------------------------------------------------
    print("Updating Title Page...")
    title_str = "“AN AGENTIC AI-BASED FRAMEWORK FOR CYBERSECURITY RISK ANALYSIS”"
    for i in range(30):
        p = doc.paragraphs[i]
        replace_text_in_paragraph(p, "“TITLE OF THE PROJECT”", title_str)
        replace_text_in_paragraph(p, "TITLE OF THE PROJECT", "AN AGENTIC AI-BASED FRAMEWORK FOR CYBERSECURITY RISK ANALYSIS")
        replace_text_in_paragraph(p, "GUIDE NAME", "Prof. Greeshma T R")
        replace_text_in_paragraph(p, "Designation, Department name", "Assistant Professor, Dept. of CSE (IOT, CS including BT)")
        replace_text_in_paragraph(p, "INFORMATION SCIENCE AND ENGINEERING", "COMPUTER SCIENCE AND ENGINEERING\n(IOT, CS including BT)")
        replace_text_in_paragraph(p, "2026- 2027", "2025-2026")

    # Table 0: Students Table
    t0 = doc.tables[0]
    students = [
        ("Anshid Muhammed K", "4DM23IC008"),
        ("Shamna K", "4DM23IC053"),
        ("Shebin Basheer", "4DM23IC054"),
        ("Shiyara S", "4DM23IC056")
    ]
    for r_idx, (name, usn) in enumerate(students):
        t0.rows[r_idx].cells[0].text = name
        t0.rows[r_idx].cells[1].text = usn
        for cell in t0.rows[r_idx].cells:
            for p in cell.paragraphs:
                for r in p.runs:
                    r.font.name = 'Times New Roman'
                    r.font.size = Pt(11)
                    r.font.bold = True

    # -------------------------------------------------------------
    # 2. Update Certificate 1 (VTU & College Format)
    # -------------------------------------------------------------
    print("Updating Certificate 1...")
    for i in range(28, 55):
        p = doc.paragraphs[i]
        replace_text_in_paragraph(p, "“TITLE OF THE PROJECT”", title_str)
        replace_text_in_paragraph(p, "DEPARTMENT OF INFORMATION SCIENCE & ENGINEERING", "DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING\n(IOT, CS including BT)")
        replace_text_in_paragraph(p, "Information Science & Engineering", "Computer Science & Engineering (IOT, CS including BT)")
        replace_text_in_paragraph(p, "Mr./Ms. STUDENT NAME(USN), Mr./Ms. STUDENT NAME(USN), Mr./Mr/STUDENT NAME(USN), and Mr./Mrs.STUDENT NAME(USN)",
                                  "Mr. Anshid Muhammed K (4DM23IC008), Ms. Shamna K (4DM23IC053), Mr. Shebin Basheer (4DM23IC054), and Ms. Shiyara S (4DM23IC056)")
        replace_text_in_paragraph(p, "2026-2027", "2025-2026")

    # Table 1: Signatories
    t1 = doc.tables[1]
    t1.rows[1].cells[0].text = "Prof. Greeshma T R"
    t1.rows[1].cells[1].text = "Dr. Shashank M Gowda"
    t1.rows[1].cells[2].text = "Dr. Abdul Kareem"
    t1.rows[2].cells[0].text = "Project Guide"
    t1.rows[2].cells[1].text = "Head of the Department"
    t1.rows[2].cells[2].text = "Principal"
    t1.rows[3].cells[0].text = "Dept. of CSE, YIT"
    t1.rows[3].cells[1].text = "Dept. of CSE, YIT"
    t1.rows[3].cells[2].text = "YIT"
    for r in t1.rows:
        for c in r.cells:
            for p in c.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for run in p.runs:
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(10.5)

    # -------------------------------------------------------------
    # 3. Update Declaration
    # -------------------------------------------------------------
    print("Updating Declaration...")
    for i in range(58, 68):
        p = doc.paragraphs[i]
        replace_text_in_paragraph(p, "“TTILE OF THE PROJECT”", title_str)
        replace_text_in_paragraph(p, "“TITLE OF THE PROJECT”", title_str)
        replace_text_in_paragraph(p, "Information Science & Engineering", "Computer Science & Engineering (IOT, CS including BT)")
        replace_text_in_paragraph(p, "Name of the Guide", "Prof. Greeshma T R")

    # Table 2: Declaration signatures table
    t2 = doc.tables[2]
    t2.rows[0].cells[0].text = "Student Name & USN"
    t2.rows[0].cells[1].text = "Signature with Date"
    set_cell_background(t2.rows[0].cells[0], "0284c7")
    set_cell_background(t2.rows[0].cells[1], "0284c7")
    for p in t2.rows[0].cells[0].paragraphs:
        for r in p.runs: r.font.color.rgb = RGBColor(255, 255, 255); r.bold = True
    for p in t2.rows[0].cells[1].paragraphs:
        for r in p.runs: r.font.color.rgb = RGBColor(255, 255, 255); r.bold = True

    for idx, (name, usn) in enumerate(students):
        t2.rows[idx+1].cells[0].text = f"{name} ({usn})"
        t2.rows[idx+1].cells[1].text = "........................................"
        for c in t2.rows[idx+1].cells:
            for p in c.paragraphs:
                for r in p.runs:
                    r.font.name = 'Times New Roman'
                    r.font.size = Pt(11)

    # -------------------------------------------------------------
    # 4. Update Acknowledgement
    # -------------------------------------------------------------
    print("Updating Acknowledgement...")
    for i in range(68, 92):
        p = doc.paragraphs[i]
        replace_text_in_paragraph(p, "“TITLE OF THE PROJECT”", title_str)
        replace_text_in_paragraph(p, "Name of the Guide", "Prof. Greeshma T R")
        replace_text_in_paragraph(p, "Dept. of ISE", "Dept. of CSE (IOT, CS including BT)")
        replace_text_in_paragraph(p, "Dr. Rameesa K", "Prof. Asmitha S E")
        replace_text_in_paragraph(p, "Prof. Deeksha K R", "Dr. Shashank M Gowda")
        replace_text_in_paragraph(p, "Assistant Professor and Head", "Professor and Head")

    # Table 3: Acknowledgement students table
    t3 = doc.tables[3]
    for idx, (name, usn) in enumerate(students):
        t3.rows[idx].cells[0].text = name
        t3.rows[idx].cells[1].text = usn
        for c in t3.rows[idx].cells:
            for p in c.paragraphs:
                for r in p.runs:
                    r.font.name = 'Times New Roman'
                    r.font.size = Pt(11)
                    r.bold = True

    # -------------------------------------------------------------
    # 5. Populate Abstract
    # -------------------------------------------------------------
    print("Updating Abstract...")
    # Find paragraph with ABSTRACT
    for i in range(90, 105):
        if "ABSTRACT" in doc.paragraphs[i].text:
            abstract_idx = i
            break
    
    # Clear empty paragraphs right after abstract
    abstract_text_1 = (
        "The increasing complexity of networks, modern web applications, connected devices, cloud services, and "
        "microservice APIs has made rigorous, continuous vulnerability assessment an imperative requirement in cybersecurity. "
        "Traditional security assessments predominantly rely on fragmented standalone tools and manual analysis, rendering the auditing "
        "process time-consuming, resource-intensive, and prone to alert fatigue. This major project presents CyberSentinel AI, an "
        "Agentic AI-based framework that unites Large Language Models (LLMs) with an Approved Check Registry to automate, orchestrate, "
        "and intelligently coordinate security assessment activities."
    )
    abstract_text_2 = (
        "Rather than replacing existing cybersecurity probing tools with a black-box AI, CyberSentinel AI positions AI as an intelligent "
        "coordination, reasoning, and synthesis layer that autonomously plans assessment sequences, interprets raw telemetry, correlates "
        "multi-vector findings, and computes a mathematically deterministic Security Posture Score (0–100 base score). To ensure safe and "
        "controlled operation in enterprise production environments, the framework incorporates defense-in-depth security guardrails, "
        "including strict RFC 1918 private IP address filtering, AWS/cloud metadata address blocking, and redirect hop DNS re-validation "
        "to prevent Server-Side Request Forgery (SSRF)."
    )
    abstract_text_3 = (
        "CyberSentinel AI features a dual-engine architecture: a 100% offline deterministic correlation engine for air-gapped environments, "
        "and an optional cloud LLM connector (Google Gemini / OpenAI GPT) that synthesizes executive summaries and business impact analyses. "
        "The system delivers a high-performance single-page web console built with React 19 and Tailwind CSS, providing real-time Server-Sent "
        "Events (SSE) progress streaming, copyable server remediation code patches, and publication-grade multi-page ReportLab PDF reports. "
        "Experimental evaluations across 31 diverse target environments validate that CyberSentinel AI achieves a 3.19x execution speedup, "
        "eliminates false positives through verified empirical telemetry, and maintains zero hallucination during risk quantification."
    )
    
    # Insert abstract text right below ABSTRACT paragraph
    p_abs1 = doc.paragraphs[abstract_idx + 1]
    p_abs1.text = abstract_text_1
    p_abs1.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_abs1.paragraph_format.line_spacing = 1.15
    p_abs1.paragraph_format.space_after = Pt(8)
    for r in p_abs1.runs: r.font.name = 'Times New Roman'; r.font.size = Pt(11.5)

    p_abs2 = doc.paragraphs[abstract_idx + 2]
    p_abs2.text = abstract_text_2
    p_abs2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_abs2.paragraph_format.line_spacing = 1.15
    p_abs2.paragraph_format.space_after = Pt(8)
    for r in p_abs2.runs: r.font.name = 'Times New Roman'; r.font.size = Pt(11.5)

    p_abs3 = doc.paragraphs[abstract_idx + 3]
    p_abs3.text = abstract_text_3
    p_abs3.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_abs3.paragraph_format.line_spacing = 1.15
    p_abs3.paragraph_format.space_after = Pt(12)
    for r in p_abs3.runs: r.font.name = 'Times New Roman'; r.font.size = Pt(11.5)

    # Keywords
    p_kw = doc.paragraphs[abstract_idx + 4]
    p_kw.text = "Keywords: Agentic AI, Large Language Models, Cybersecurity Risk Analysis, Vulnerability Assessment, Server-Side Request Forgery (SSRF), Deterministic Posture Scoring, ReportLab, Server-Sent Events (SSE)."
    p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for r in p_kw.runs:
        r.font.name = 'Times New Roman'
        r.font.size = Pt(11)
        r.font.bold = True

    # -------------------------------------------------------------
    # 6. Update Table of Contents (Table 4 & Table 5)
    # -------------------------------------------------------------
    print("Updating Table of Contents...")
    # Table 4 & Table 5 in template
    # Let's populate Table 4 with clean, comprehensive chapter entries
    t4 = doc.tables[4]
    toc_data = [
        ["", "DECLARATION", "I"],
        ["", "ACKNOWLEDGEMENT", "II"],
        ["", "ABSTRACT", "III"],
        ["", "TABLE OF CONTENTS", "IV"],
        ["", "LIST OF FIGURES", "VI"],
        ["", "LIST OF TABLES", "VII"],
        ["", "ABBREVIATIONS & NOMENCLATURE", "VIII"],
        ["1", "INTRODUCTION", "1"],
        ["", "1.1 Academic & Industrial Background", "1"],
        ["", "1.2 Evolution of Cybersecurity Assessment Methodologies", "2"],
        ["", "1.3 Critical Challenges in Conventional Security Auditing", "3"],
        ["", "1.4 The Paradigm of Agentic AI in Security Operations", "4"],
        ["", "1.5 Problem Statement", "5"],
        ["", "1.6 Aim & Key Objectives", "6"],
        ["", "1.7 Organization of the Report", "7"],
        ["2", "LITERATURE SURVEY", "8"],
        ["", "2.1 Overview of Contemporary Research in AI and Cybersecurity", "8"],
        ["", "2.2 Review of Key Literature (Papers [1] to [9])", "9"],
        ["", "2.3 Comparative Summary of Surveyed Literature", "13"],
        ["", "2.4 Identified Research Gaps and Motivation", "14"],
        ["3", "SYSTEM REQUIREMENT ANALYSIS AND SPECIFICATION", "16"]
    ]
    for r_idx in range(len(toc_data)):
        if r_idx + 1 < len(t4.rows):
            t4.rows[r_idx + 1].cells[0].text = toc_data[r_idx][0]
            t4.rows[r_idx + 1].cells[1].text = toc_data[r_idx][1]
            t4.rows[r_idx + 1].cells[2].text = toc_data[r_idx][2]

    # Populate Table 5 (continuation of TOC)
    t5 = doc.tables[5]
    toc_data_cont = [
        ["", "3.1 Functional Requirements (3.1.1 to 3.1.8)", "16"],
        ["", "3.2 Non-Functional Requirements", "19"],
        ["", "3.3 Hardware Requirements", "20"],
        ["", "3.4 Software Requirements", "21"],
        ["", "3.5 Security Requirements and Safety Guardrails", "22"],
        ["4", "SYSTEM ANALYSIS", "24"],
        ["", "4.1 Existing System Analysis & Limitations", "24"],
        ["", "4.2 Proposed System: CyberSentinel AI Framework", "27"],
        ["5", "SYSTEM DESIGN", "30"],
        ["", "5.1 Architecture Design", "30"],
        ["", "5.2 Use Case Diagram", "32"],
        ["", "5.3 Data Flow Diagrams (Level 0 and Level 1)", "34"],
        ["", "5.4 UML Class Diagram", "36"],
        ["", "5.5 System Flowcharts", "38"],
        ["", "5.6 UML Sequence Diagram", "41"],
        ["6", "SYSTEM IMPLEMENTATION", "43"],
        ["", "6.1 Backend Architecture & Asynchronous Core", "43"],
        ["", "6.2 Agentic Reasoning & Planning Engine", "45"],
        ["", "6.3 Approved Check Registry & Core Probe Implementation", "47"],
        ["", "6.4 Safety Guardrails & Anti-SSRF Implementation", "52"],
        ["", "6.5 Frontend User Interface Implementation", "54"],
        ["", "6.6 Reporting & PDF Generation Engine", "56"],
        ["7", "SOFTWARE TESTING", "58"],
        ["", "7.1 Unit Testing", "58"],
        ["", "7.2 Integration Testing", "60"],
        ["", "7.3 System Testing", "61"],
        ["", "7.4 Acceptance Testing", "62"],
        ["", "7.5 Regression Testing", "63"],
        ["", "7.6 Performance Testing", "63"],
        ["", "7.7 Security Testing & Guardrail Verification", "64"],
        ["", "7.8 Testing for the AI & Model Reasoning Engine", "65"],
        ["8", "RESULTS", "67"],
        ["", "8.1 Experimental Environment and Setup", "67"],
        ["", "8.2 Assessment Findings and Vulnerability Breakdown", "68"],
        ["", "8.3 Security Posture Score Distribution", "70"],
        ["", "8.4 User Interface Visuals and System Walkthrough", "72"],
        ["", "8.5 Generated Technical & Executive PDF Audit Reports", "75"],
        ["9", "CONCLUSION AND FUTURE WORK", "77"],
        ["", "9.1 Conclusion", "77"],
        ["", "9.2 Future Scope and Enhancements", "78"],
        ["", "REFERENCES", "81"]
    ]
    for r_idx in range(len(toc_data_cont)):
        if r_idx < len(t5.rows):
            t5.rows[r_idx].cells[0].text = toc_data_cont[r_idx][0]
            t5.rows[r_idx].cells[1].text = toc_data_cont[r_idx][1]
            t5.rows[r_idx].cells[2].text = toc_data_cont[r_idx][2]

    # -------------------------------------------------------------
    # 7. Update List of Figures (Table 6)
    # -------------------------------------------------------------
    print("Updating List of Figures...")
    t6 = doc.tables[6]
    figs_data = [
        ["3.1", "System Architecture Block Diagram", "23"],
        ["4.1", "Comparison of Conventional Scanners vs CyberSentinel AI", "29"],
        ["5.1", "High-Level System Architecture and Component Interaction", "31"],
        ["5.2", "UML Use Case Diagram of CyberSentinel AI Platform", "33"],
        ["5.3", "Data Flow Diagram - Level 0 (Context Level Diagram)", "34"],
        ["5.4", "Data Flow Diagram - Level 1 (Functional Decomposition)", "35"],
        ["5.5", "UML Class Diagram of Assessment System", "37"],
        ["5.6", "End-to-End System Flowchart", "39"],
        ["5.7", "UML Sequence Diagram of Assessment Lifecycle", "42"],
        ["6.1", "Implementation Code: Check Registry & Concurrency Controller", "48"],
        ["6.2", "Implementation Code: SSRF Defense & IP Scope Guardrails", "53"],
        ["8.1", "CyberSentinel AI Overview Web Dashboard Interface", "72"],
        ["8.2", "Distribution of Identified Vulnerability Severities (166 Findings)", "69"],
        ["8.3", "Distribution of Security Posture Scores across Evaluated Targets", "71"]
    ]
    for r_idx, (f_num, f_title, f_page) in enumerate(figs_data):
        if r_idx + 1 < len(t6.rows):
            t6.rows[r_idx + 1].cells[0].text = f_num
            t6.rows[r_idx + 1].cells[1].text = f_title
            t6.rows[r_idx + 1].cells[2].text = f_page

    # -------------------------------------------------------------
    # 8. Update List of Tables (Table 7)
    # -------------------------------------------------------------
    print("Updating List of Tables...")
    t7 = doc.tables[7]
    tables_data = [
        ["2.1", "Comparative Summary of Surveyed Literature and Research Gaps", "13"],
        ["3.1", "Minimum and Recommended Hardware Specifications", "20"],
        ["3.2", "Software Environment and Technology Stack Specifications", "21"],
        ["4.1", "Feature Comparison: Conventional Scanners vs CyberSentinel AI", "28"],
        ["6.1", "Approved Check Registry Matrix and Evaluated Telemetry", "47"],
        ["7.1", "Unit Test Cases for Security Inspection Probes & Scoring", "59"],
        ["7.2", "Integration Test Results across Internal Component Boundaries", "60"],
        ["7.3", "AI Reasoning Engine Evaluation: Deterministic vs Generative LLM", "66"]
    ]
    # Expand t7 if needed
    while len(t7.rows) < len(tables_data) + 1:
        t7.add_row()
    for r_idx, (t_num, t_title, t_page) in enumerate(tables_data):
        t7.rows[r_idx + 1].cells[0].text = t_num
        t7.rows[r_idx + 1].cells[1].text = t_title
        t7.rows[r_idx + 1].cells[2].text = t_page

    # -------------------------------------------------------------
    # 9. Clear Out Old Chapter Placeholder Paragraphs
    # -------------------------------------------------------------
    print("Clearing out template placeholder paragraphs...")
    # Find start of Chapter 1
    ch1_start_idx = None
    for i in range(180, len(doc.paragraphs)):
        if "CHAPTER 1" in doc.paragraphs[i].text:
            ch1_start_idx = i
            break
    
    # We will remove or blank out paragraphs from ch1_start_idx to the end
    p_elements = [p._p for p in doc.paragraphs[ch1_start_idx:]]
    for p_elem in p_elements:
        p_elem.getparent().remove(p_elem)

    print(f"Removed old placeholder paragraphs starting at P{ch1_start_idx}. Now appending complete chapters...")

    # -------------------------------------------------------------
    # 10. Append Chapter 1
    # -------------------------------------------------------------
    print("Appending Chapter 1: INTRODUCTION...")
    add_chapter_heading(doc, "1", ch1.CH1_TITLE)
    for sec_num, sec_title, sec_body in ch1.CH1_SECTIONS:
        add_section_heading(doc, sec_num, sec_title)
        paragraphs = sec_body.split("\n\n")
        for p_txt in paragraphs:
            if p_txt.strip():
                add_styled_paragraph(doc, p_txt.strip())

    # -------------------------------------------------------------
    # 11. Append Chapter 2
    # -------------------------------------------------------------
    print("Appending Chapter 2: LITERATURE SURVEY...")
    add_chapter_heading(doc, "2", ch2.CH2_TITLE)
    for sec_num, sec_title, sec_body in ch2.CH2_SECTIONS:
        add_section_heading(doc, sec_num, sec_title)
        paragraphs = sec_body.split("\n\n")
        for p_txt in paragraphs:
            if p_txt.strip():
                add_styled_paragraph(doc, p_txt.strip())
        if sec_num == "2.3":
            add_table_data(doc, ch2.TABLE_2_1_HEADERS, ch2.TABLE_2_1_ROWS, "2.1", "Comparative Summary of Surveyed Literature and Research Gaps", [0.8, 1.1, 1.1, 1.5, 1.5, 1.5])

    # -------------------------------------------------------------
    # 12. Append Chapter 3
    # -------------------------------------------------------------
    print("Appending Chapter 3: SYSTEM REQUIREMENT ANALYSIS...")
    add_chapter_heading(doc, "3", ch34.CH3_TITLE)
    for sec_num, sec_title, sec_body in ch34.CH3_SECTIONS:
        if len(sec_num.split(".")) == 2:
            add_section_heading(doc, sec_num, sec_title)
        else:
            add_subsection_heading(doc, sec_num, sec_title)
        paragraphs = sec_body.split("\n\n")
        for p_txt in paragraphs:
            if p_txt.strip():
                add_styled_paragraph(doc, p_txt.strip())
        if sec_num == "3.3":
            add_table_data(doc, ch34.TABLE_3_1_HEADERS, ch34.TABLE_3_1_ROWS, "3.1", "Minimum and Recommended Hardware Specifications", [1.8, 2.5, 2.8])
        elif sec_num == "3.4":
            add_table_data(doc, ch34.TABLE_3_2_HEADERS, ch34.TABLE_3_2_ROWS, "3.2", "Software Environment and Technology Stack Specifications", [1.4, 1.8, 1.4, 2.5])
        elif sec_num == "3.5":
            add_figure_with_caption(doc, f"{FIG_DIR}/fig_arch_block_diagram.png", "System Architecture Block Diagram of CyberSentinel AI", "3.1", 6.2)

    # -------------------------------------------------------------
    # 13. Append Chapter 4
    # -------------------------------------------------------------
    print("Appending Chapter 4: SYSTEM ANALYSIS...")
    add_chapter_heading(doc, "4", ch34.CH4_TITLE)
    for sec_num, sec_title, sec_body in ch34.CH4_SECTIONS:
        if len(sec_num.split(".")) == 2:
            add_section_heading(doc, sec_num, sec_title)
        else:
            add_subsection_heading(doc, sec_num, sec_title)
        paragraphs = sec_body.split("\n\n")
        for p_txt in paragraphs:
            if p_txt.strip():
                add_styled_paragraph(doc, p_txt.strip())
        if sec_num == "4.2.5":
            add_table_data(doc, ch34.TABLE_4_1_HEADERS, ch34.TABLE_4_1_ROWS, "4.1", "Feature Comparison: Conventional Scanners vs CyberSentinel AI", [1.8, 2.6, 2.7])
            add_figure_with_caption(doc, f"{FIG_DIR}/fig_existing_vs_proposed.png", "Comparison of Conventional Scanners vs CyberSentinel AI Framework", "4.1", 6.2)

    # -------------------------------------------------------------
    # 14. Append Chapter 5
    # -------------------------------------------------------------
    print("Appending Chapter 5: SYSTEM DESIGN...")
    add_chapter_heading(doc, "5", ch5.CH5_TITLE)
    for sec_num, sec_title, sec_body in ch5.CH5_SECTIONS:
        if len(sec_num.split(".")) == 2:
            add_section_heading(doc, sec_num, sec_title)
        else:
            add_subsection_heading(doc, sec_num, sec_title)
        paragraphs = sec_body.split("\n\n")
        for p_txt in paragraphs:
            if p_txt.strip():
                add_styled_paragraph(doc, p_txt.strip())
        
        # Insert corresponding diagrams
        if sec_num == "5.1":
            add_figure_with_caption(doc, f"{FIG_DIR}/fig_arch_block_diagram.png", "High-Level System Architecture and Component Interaction", "5.1", 6.2)
        elif sec_num == "5.2":
            add_figure_with_caption(doc, f"{FIG_DIR}/fig_use_case_diagram.png", "UML Use Case Diagram of CyberSentinel AI Platform", "5.2", 6.0)
        elif sec_num == "5.3.1":
            add_figure_with_caption(doc, f"{FIG_DIR}/fig_dfd_level_0.png", "Data Flow Diagram - Level 0 (Context Level Diagram)", "5.3", 5.8)
        elif sec_num == "5.3.2":
            add_figure_with_caption(doc, f"{FIG_DIR}/fig_dfd_level_1.png", "Data Flow Diagram - Level 1 (Functional Decomposition)", "5.4", 6.2)
        elif sec_num == "5.4":
            add_figure_with_caption(doc, f"{FIG_DIR}/fig_class_diagram.png", "UML Class Diagram of CyberSentinel AI Assessment Entities", "5.5", 6.2)
        elif sec_num == "5.5.1":
            add_figure_with_caption(doc, f"{FIG_DIR}/fig_system_flowchart.png", "End-to-End System Flowchart", "5.6", 5.5)
        elif sec_num == "5.6":
            add_figure_with_caption(doc, f"{FIG_DIR}/fig_sequence_diagram.png", "UML Sequence Diagram of Security Assessment Lifecycle", "5.7", 6.2)

    # -------------------------------------------------------------
    # 15. Append Chapter 6
    # -------------------------------------------------------------
    print("Appending Chapter 6: SYSTEM IMPLEMENTATION...")
    add_chapter_heading(doc, "6", ch6.CH6_TITLE)
    for sec_num, sec_title, sec_body in ch6.CH6_SECTIONS:
        if len(sec_num.split(".")) == 2:
            add_section_heading(doc, sec_num, sec_title)
        else:
            add_subsection_heading(doc, sec_num, sec_title)
        paragraphs = sec_body.split("\n\n")
        for p_txt in paragraphs:
            if p_txt.strip():
                add_styled_paragraph(doc, p_txt.strip())
        
        if sec_num == "6.3":
            add_table_data(doc, ch6.TABLE_6_1_HEADERS, ch6.TABLE_6_1_ROWS, "6.1", "Approved Check Registry Matrix and Evaluated Telemetry", [1.5, 1.6, 1.4, 2.0, 1.0])
            add_figure_with_caption(doc, f"{FIG_DIR}/fig_code_registry.png", "Implementation Code: Check Registry & Concurrency Controller", "6.1", 6.2)
        elif sec_num == "6.4":
            add_figure_with_caption(doc, f"{FIG_DIR}/fig_code_safety.png", "Implementation Code: SSRF Defense & IP Scope Guardrails", "6.2", 6.2)

    # -------------------------------------------------------------
    # 16. Append Chapter 7
    # -------------------------------------------------------------
    print("Appending Chapter 7: SOFTWARE TESTING...")
    add_chapter_heading(doc, "7", ch789.CH7_TITLE)
    for sec_num, sec_title, sec_body in ch789.CH7_SECTIONS:
        add_section_heading(doc, sec_num, sec_title)
        paragraphs = sec_body.split("\n\n")
        for p_txt in paragraphs:
            if p_txt.strip():
                add_styled_paragraph(doc, p_txt.strip())
        if sec_num == "7.1":
            add_table_data(doc, ch789.TABLE_7_1_HEADERS, ch789.TABLE_7_1_ROWS, "7.1", "Unit Test Cases for Security Inspection Probes & Scoring", [0.9, 1.1, 1.8, 1.8, 1.8, 0.7])
        elif sec_num == "7.2":
            add_table_data(doc, ch789.TABLE_7_2_HEADERS, ch789.TABLE_7_2_ROWS, "7.2", "Integration Test Results across Internal Component Boundaries", [1.0, 1.4, 1.8, 2.2, 0.7])
        elif sec_num == "7.8":
            add_table_data(doc, ch789.TABLE_7_4_HEADERS, ch789.TABLE_7_4_ROWS, "7.3", "AI Reasoning Engine Evaluation: Deterministic vs Generative LLM", [1.5, 1.8, 1.8, 1.1])

    # -------------------------------------------------------------
    # 17. Append Chapter 8
    # -------------------------------------------------------------
    print("Appending Chapter 8: RESULTS...")
    add_chapter_heading(doc, "8", ch789.CH8_TITLE)
    for sec_num, sec_title, sec_body in ch789.CH8_SECTIONS:
        add_section_heading(doc, sec_num, sec_title)
        paragraphs = sec_body.split("\n\n")
        for p_txt in paragraphs:
            if p_txt.strip():
                add_styled_paragraph(doc, p_txt.strip())
        
        if sec_num == "8.2":
            add_figure_with_caption(doc, f"{FIG_DIR}/fig_results_severity.png", "Distribution of Identified Vulnerability Severities (166 Findings across 31 Targets)", "8.2", 5.8)
        elif sec_num == "8.3":
            add_figure_with_caption(doc, f"{FIG_DIR}/fig_results_posture.png", "Distribution of Security Posture Scores across 31 Evaluated Targets", "8.3", 5.8)
        elif sec_num == "8.4":
            if os.path.exists(f"{FIG_DIR}/gui_overview.png"):
                add_figure_with_caption(doc, f"{FIG_DIR}/gui_overview.png", "CyberSentinel AI Overview Web Dashboard Interface", "8.1", 6.2)

    # -------------------------------------------------------------
    # 18. Append Chapter 9
    # -------------------------------------------------------------
    print("Appending Chapter 9: CONCLUSION AND FUTURE WORK...")
    add_chapter_heading(doc, "9", ch789.CH9_TITLE)
    for sec_num, sec_title, sec_body in ch789.CH9_SECTIONS:
        add_section_heading(doc, sec_num, sec_title)
        paragraphs = sec_body.split("\n\n")
        for p_txt in paragraphs:
            if p_txt.strip():
                add_styled_paragraph(doc, p_txt.strip())

    # -------------------------------------------------------------
    # 19. Append References
    # -------------------------------------------------------------
    print("Appending References...")
    doc.add_page_break()
    p_ref = doc.add_paragraph()
    p_ref.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ref.paragraph_format.space_before = Pt(18)
    p_ref.paragraph_format.space_after = Pt(18)
    r_ref = p_ref.add_run("REFERENCES")
    r_ref.font.name = 'Times New Roman'
    r_ref.font.size = Pt(16)
    r_ref.bold = True
    r_ref.font.color.rgb = RGBColor(15, 23, 42)

    for ref_entry in ch789.REFERENCES_LIST:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.left_indent = Inches(0.4)
        p.paragraph_format.first_line_indent = Inches(-0.4)
        r = p.add_run(ref_entry)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(11)

    print(f"Saving final completed document to {OUTPUT_PATH}...")
    doc.save(OUTPUT_PATH)
    file_size = os.path.getsize(OUTPUT_PATH)
    print(f"Report generation complete! Output file size: {file_size} bytes")

if __name__ == '__main__':
    build_report()
