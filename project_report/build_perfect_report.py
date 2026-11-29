import os
import zipfile
import re
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

import chapter_1_content as ch1
import chapter_2_content as ch2
import chapter_3_4_content as ch34
import chapter_5_content as ch5
import chapter_6_content as ch6
import chapter_7_8_9_content as ch789

TEMPLATE_SRC = 'project_report/Template_PROJECT_GROUP_REPORT.docx'
TEMP_DOCX = 'project_report/temp_stage1.docx'
FINAL_DOCX = 'project_report/PROJECT_REPORT_AN_AGENTIC_AI_BASED_FRAMEWORK_FOR_CYBERSECURITY_RISK_ANALYSIS.docx'
DOWNLOADS_DOCX = 'C:/Users/ACER/Downloads/PROJECT_REPORT_AN_AGENTIC_AI_BASED_FRAMEWORK_FOR_CYBERSECURITY_RISK_ANALYSIS.docx'
FIG_DIR = 'project_report/figures'

GUIDE_NAME = "Dr. ANOOP KUMAR SRIVASTAVA"
GUIDE_DEPT = "Department of CSE(IOT, CSBT)"
GUIDE_COLLEGE = "YIT, MOODBIDRI."
PROJECT_TITLE = "“AN AGENTIC AI-BASED FRAMEWORK FOR CYBERSECURITY RISK ANALYSIS”"
PROJECT_TITLE_RAW = "AN AGENTIC AI-BASED FRAMEWORK FOR CYBERSECURITY RISK ANALYSIS"

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def add_body_paragraph(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    
    # Critical Fix for word-stretching:
    # If a line is short, ends with colon, starts with bullet/number -> MUST ALIGN LEFT!
    is_left_aligned = (
        text.endswith(":") or
        len(text) < 75 or
        text.startswith("•") or
        text.startswith("-") or
        any(text.startswith(f"{n}.") for n in range(1, 25))
    )
    
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT if is_left_aligned else WD_ALIGN_PARAGRAPH.JUSTIFY
    
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    return p

def add_chapter_heading(doc, chapter_num, title):
    doc.add_page_break()
    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(16)
    p1.paragraph_format.space_after = Pt(4)
    r1 = p1.add_run(f"CHAPTER {chapter_num}")
    r1.font.name = 'Times New Roman'
    r1.font.size = Pt(16)
    r1.bold = True
    r1.font.color.rgb = RGBColor(15, 23, 42)

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(14)
    r2 = p2.add_run(title)
    r2.font.name = 'Times New Roman'
    r2.font.size = Pt(15)
    r2.bold = True
    r2.font.color.rgb = RGBColor(2, 132, 199)
    return p2

def add_section_heading(doc, number_str, title):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(f"{number_str}  {title}")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(13.5)
    r.bold = True
    r.font.color.rgb = RGBColor(15, 23, 42)
    return p

def add_subsection_heading(doc, number_str, title):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(f"{number_str}  {title}")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(12)
    r.bold = True
    r.font.color.rgb = RGBColor(30, 41, 59)
    return p

def add_figure(doc, img_rel_path, caption_text, fig_num_str, width_inches=6.0):
    if os.path.exists(img_rel_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(2)
        run_img = p_img.add_run()
        run_img.add_picture(img_rel_path, width=Inches(width_inches))
        
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(10)
        r_num = p_cap.add_run(f"Figure {fig_num_str}: ")
        r_num.font.name = 'Times New Roman'
        r_num.font.size = Pt(10.5)
        r_num.bold = True
        
        r_txt = p_cap.add_run(caption_text)
        r_txt.font.name = 'Times New Roman'
        r_txt.font.size = Pt(10.5)
        r_txt.italic = True

def add_table(doc, headers, rows_data, table_num_str, table_title, col_widths=None):
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_cap.paragraph_format.space_before = Pt(10)
    p_cap.paragraph_format.space_after = Pt(3)
    r_num = p_cap.add_run(f"Table {table_num_str}: ")
    r_num.font.name = 'Times New Roman'
    r_num.font.size = Pt(10.5)
    r_num.bold = True
    r_txt = p_cap.add_run(table_title)
    r_txt.font.name = 'Times New Roman'
    r_txt.font.size = Pt(10.5)
    r_txt.italic = True

    table = doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    # Header Row
    hdr_cells = table.rows[0].cells
    for i, header_text in enumerate(headers):
        hdr_cells[i].text = header_text
        set_cell_background(hdr_cells[i], "0284c7")
        set_cell_margins(hdr_cells[i], top=100, bottom=100, left=120, right=120)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs:
            r.font.name = 'Times New Roman'
            r.font.size = Pt(9.5)
            r.font.bold = True
            r.font.color.rgb = RGBColor(255, 255, 255)

    # Data Rows
    for r_idx, row in enumerate(rows_data):
        row_cells = table.rows[r_idx + 1].cells
        bg_color = "f8fafc" if r_idx % 2 == 1 else "ffffff"
        for c_idx, val in enumerate(row):
            row_cells[c_idx].text = str(val)
            set_cell_background(row_cells[c_idx], bg_color)
            set_cell_margins(row_cells[c_idx], top=80, bottom=80, left=120, right=120)
            p = row_cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx > 0 else WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(9)

    if col_widths:
        for row in table.rows:
            for idx, width in enumerate(col_widths):
                row.cells[idx].width = Inches(width)

    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(0)
    p_after.paragraph_format.space_after = Pt(6)

def replace_text_in_paragraph(p, search_text, replace_text):
    if search_text in p.text:
        for r in p.runs:
            if search_text in r.text:
                r.text = r.text.replace(search_text, replace_text)
                return True
        full_text = p.text.replace(search_text, replace_text)
        p.text = full_text
        return True
    return False

def run_stage_1():
    print(f"Opening template {TEMPLATE_SRC}...")
    doc = docx.Document(TEMPLATE_SRC)

    # 1. Update Title Page
    print("Formatting Title Page...")
    for i in range(28):
        p = doc.paragraphs[i]
        replace_text_in_paragraph(p, "“TITLE OF THE PROJECT”", PROJECT_TITLE)
        replace_text_in_paragraph(p, "TITLE OF THE PROJECT", PROJECT_TITLE_RAW)
        replace_text_in_paragraph(p, "GUIDE NAME", GUIDE_NAME)
        replace_text_in_paragraph(p, "Designation, Department name", f"{GUIDE_DEPT}\n{GUIDE_COLLEGE}")
        replace_text_in_paragraph(p, "INFORMATION SCIENCE AND ENGINEERING", "COMPUTER SCIENCE AND ENGINEERING\n(IOT, CS including BT)")
        replace_text_in_paragraph(p, "2026- 2027", "2025-2026")
        
        # Balance line spacing on title page so it never overflows
        if p.paragraph_format.space_before and p.paragraph_format.space_before.pt > 20:
            p.paragraph_format.space_before = Pt(8)
        if p.paragraph_format.space_after and p.paragraph_format.space_after.pt > 20:
            p.paragraph_format.space_after = Pt(8)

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

    # 2. Update Certificate 1
    print("Updating Certificate 1...")
    for i in range(28, 55):
        p = doc.paragraphs[i]
        replace_text_in_paragraph(p, "“TITLE OF THE PROJECT”", PROJECT_TITLE)
        replace_text_in_paragraph(p, "DEPARTMENT OF INFORMATION SCIENCE & ENGINEERING", "DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING\n(IOT, CS including BT)")
        replace_text_in_paragraph(p, "Information Science & Engineering", "Computer Science & Engineering (IOT, CS including BT)")
        replace_text_in_paragraph(p, "Mr./Ms. STUDENT NAME(USN), Mr./Ms. STUDENT NAME(USN), Mr./Mr/STUDENT NAME(USN), and Mr./Mrs.STUDENT NAME(USN)",
                                  "Mr. Anshid Muhammed K (4DM23IC008), Ms. Shamna K (4DM23IC053), Mr. Shebin Basheer (4DM23IC054), and Ms. Shiyara S (4DM23IC056)")
        replace_text_in_paragraph(p, "2026-2027", "2025-2026")

    # Table 1: Signatories with Dr. ANOOP KUMAR SRIVASTAVA
    t1 = doc.tables[1]
    t1.rows[1].cells[0].text = GUIDE_NAME
    t1.rows[1].cells[1].text = "Dr. Shashank M Gowda"
    t1.rows[1].cells[2].text = "Dr. Abdul Kareem"
    t1.rows[2].cells[0].text = "Project Guide"
    t1.rows[2].cells[1].text = "Head of the Department"
    t1.rows[2].cells[2].text = "Principal"
    t1.rows[3].cells[0].text = "Dept. of CSE(IOT, CSBT), YIT"
    t1.rows[3].cells[1].text = "Dept. of CSE(IOT, CSBT), YIT"
    t1.rows[3].cells[2].text = "YIT"
    for r in t1.rows:
        for c in r.cells:
            for p in c.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for run in p.runs:
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(10)

    # 3. Update Declaration
    print("Updating Declaration...")
    for i in range(58, 68):
        p = doc.paragraphs[i]
        replace_text_in_paragraph(p, "“TTILE OF THE PROJECT”", PROJECT_TITLE)
        replace_text_in_paragraph(p, "“TITLE OF THE PROJECT”", PROJECT_TITLE)
        replace_text_in_paragraph(p, "Information Science & Engineering", "Computer Science & Engineering (IOT, CS including BT)")
        replace_text_in_paragraph(p, "Name of the Guide", GUIDE_NAME)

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
                    r.font.size = Pt(10.5)

    # 4. Update Acknowledgement
    print("Updating Acknowledgement...")
    for i in range(68, 92):
        p = doc.paragraphs[i]
        replace_text_in_paragraph(p, "“TITLE OF THE PROJECT”", PROJECT_TITLE)
        replace_text_in_paragraph(p, "Name of the Guide", GUIDE_NAME)
        replace_text_in_paragraph(p, "Prof. Greeshma T R", GUIDE_NAME)
        replace_text_in_paragraph(p, "Dept. of ISE", "Dept. of CSE(IOT, CSBT)")
        replace_text_in_paragraph(p, "Dr. Rameesa K", "Prof. Asmitha S E")
        replace_text_in_paragraph(p, "Prof. Deeksha K R", "Dr. Shashank M Gowda")
        replace_text_in_paragraph(p, "Assistant Professor and Head", "Professor and Head")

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

    # 5. Populate Abstract and Remove Blank Pages
    print("Populating Abstract and cleaning empty paragraphs...")
    abstract_idx = None
    for i in range(90, 110):
        if "ABSTRACT" in doc.paragraphs[i].text:
            abstract_idx = i
            break

    abstract_p1 = (
        "The increasing complexity of modern networks, web applications, cloud services, and microservices has made "
        "vulnerability assessment an essential requirement in cybersecurity. Traditional security auditing often relies on multiple "
        "independent tools and manual analysis, making the process time-consuming, fragmented, and vulnerable to alert fatigue. "
        "This project proposes CyberSentinel AI, an Agentic AI-based framework that integrates Large Language Models (LLMs) with an "
        "Approved Check Registry to automate and intelligently coordinate security assessment activities."
    )
    abstract_p2 = (
        "Rather than replacing existing security tools with an unpredictable model, CyberSentinel AI positions AI as an intelligent "
        "coordination and analysis layer that plans assessment activities, interprets probe telemetry, correlates findings across multiple vectors, "
        "and computes a deterministic Security Posture Score (0–100 base score). To ensure safe and controlled operation, the framework incorporates "
        "defense-in-depth security guardrails, including strict RFC 1918 private IP address filtering, AWS/cloud metadata address blocking, "
        "and redirect hop DNS re-validation to prevent Server-Side Request Forgery (SSRF)."
    )
    abstract_p3 = (
        "The framework features a dual-engine architecture: a 100% offline deterministic correlation engine for air-gapped environments, and an "
        "optional cloud LLM connector (Google Gemini / OpenAI GPT) that synthesizes executive summaries, business impact evaluations, and "
        "prioritized remediation code patches. A modern web console built with React 19 and Tailwind CSS provides real-time Server-Sent Events (SSE) "
        "telemetry streaming and publication-grade multi-page ReportLab PDF export. Experimental evaluations across 31 diverse target environments "
        "demonstrate a 3.19x execution speedup, zero false positives on empirical probes, and complete scoring reproducibility."
    )

    doc.paragraphs[abstract_idx + 1].text = abstract_p1
    doc.paragraphs[abstract_idx + 1].alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    doc.paragraphs[abstract_idx + 1].paragraph_format.line_spacing = 1.15
    doc.paragraphs[abstract_idx + 1].paragraph_format.space_after = Pt(6)

    doc.paragraphs[abstract_idx + 2].text = abstract_p2
    doc.paragraphs[abstract_idx + 2].alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    doc.paragraphs[abstract_idx + 2].paragraph_format.line_spacing = 1.15
    doc.paragraphs[abstract_idx + 2].paragraph_format.space_after = Pt(6)

    doc.paragraphs[abstract_idx + 3].text = abstract_p3
    doc.paragraphs[abstract_idx + 3].alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    doc.paragraphs[abstract_idx + 3].paragraph_format.line_spacing = 1.15
    doc.paragraphs[abstract_idx + 3].paragraph_format.space_after = Pt(10)

    doc.paragraphs[abstract_idx + 4].text = "Keywords: Agentic AI, Large Language Models, Cybersecurity Risk Analysis, Vulnerability Assessment, Server-Side Request Forgery (SSRF), Deterministic Posture Scoring, ReportLab, Server-Sent Events (SSE)."
    doc.paragraphs[abstract_idx + 4].alignment = WD_ALIGN_PARAGRAPH.LEFT
    for r in doc.paragraphs[abstract_idx + 4].runs:
        r.font.bold = True
        r.font.size = Pt(11)

    # Find TABLE OF CONTENTS paragraph
    toc_idx = None
    for i in range(abstract_idx + 5, len(doc.paragraphs)):
        if "TABLE OF CONTENTS" in doc.paragraphs[i].text:
            toc_idx = i
            break

    # DELETE all the empty paragraphs between abstract and TOC (which caused the blank page with III!)
    print(f"Removing empty paragraphs between Abstract (P{abstract_idx+5}) and TOC (P{toc_idx})...")
    for i in range(abstract_idx + 5, toc_idx):
        p_elem = doc.paragraphs[i]._p
        if p_elem.getparent() is not None:
            p_elem.getparent().remove(p_elem)

    # 6. Update Table of Contents (Table 4 & Table 5)
    print("Updating Table of Contents tables...")
    t4 = doc.tables[4]
    toc_data_1 = [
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
    for r_idx in range(len(toc_data_1)):
        if r_idx + 1 < len(t4.rows):
            t4.rows[r_idx + 1].cells[0].text = toc_data_1[r_idx][0]
            t4.rows[r_idx + 1].cells[1].text = toc_data_1[r_idx][1]
            t4.rows[r_idx + 1].cells[2].text = toc_data_1[r_idx][2]

    t5 = doc.tables[5]
    toc_data_2 = [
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
    for r_idx in range(len(toc_data_2)):
        if r_idx < len(t5.rows):
            t5.rows[r_idx].cells[0].text = toc_data_2[r_idx][0]
            t5.rows[r_idx].cells[1].text = toc_data_2[r_idx][1]
            t5.rows[r_idx].cells[2].text = toc_data_2[r_idx][2]

    # 7. Update List of Figures & Tables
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
    while len(t7.rows) < len(tables_data) + 1:
        t7.add_row()
    for r_idx, (t_num, t_title, t_page) in enumerate(tables_data):
        t7.rows[r_idx + 1].cells[0].text = t_num
        t7.rows[r_idx + 1].cells[1].text = t_title
        t7.rows[r_idx + 1].cells[2].text = t_page

    # 8. Remove old placeholder paragraphs from Chapter 1 to end
    ch1_start_idx = None
    for i in range(120, len(doc.paragraphs)):
        if "CHAPTER 1" in doc.paragraphs[i].text:
            ch1_start_idx = i
            break

    p_elements = [p._p for p in doc.paragraphs[ch1_start_idx:]]
    for p_elem in p_elements:
        if p_elem.getparent() is not None:
            p_elem.getparent().remove(p_elem)

    # 9. Append Clean, Professional Chapters 1 to 9
    print("Appending Chapter 1...")
    add_chapter_heading(doc, "1", ch1.CH1_TITLE)
    for sec_num, sec_title, sec_body in ch1.CH1_SECTIONS:
        add_section_heading(doc, sec_num, sec_title)
        for p_txt in sec_body.split("\n\n"):
            if p_txt.strip():
                add_body_paragraph(doc, p_txt.strip())

    print("Appending Chapter 2...")
    add_chapter_heading(doc, "2", ch2.CH2_TITLE)
    for sec_num, sec_title, sec_body in ch2.CH2_SECTIONS:
        add_section_heading(doc, sec_num, sec_title)
        for p_txt in sec_body.split("\n\n"):
            if p_txt.strip():
                add_body_paragraph(doc, p_txt.strip())
        if sec_num == "2.3":
            add_table(doc, ch2.TABLE_2_1_HEADERS, ch2.TABLE_2_1_ROWS, "2.1", "Comparative Summary of Surveyed Literature and Research Gaps", [0.8, 1.1, 1.1, 1.5, 1.5, 1.5])

    print("Appending Chapter 3...")
    add_chapter_heading(doc, "3", ch34.CH3_TITLE)
    for sec_num, sec_title, sec_body in ch34.CH3_SECTIONS:
        if len(sec_num.split(".")) == 2:
            add_section_heading(doc, sec_num, sec_title)
        else:
            add_subsection_heading(doc, sec_num, sec_title)
        for p_txt in sec_body.split("\n\n"):
            if p_txt.strip():
                add_body_paragraph(doc, p_txt.strip())
        if sec_num == "3.3":
            add_table(doc, ch34.TABLE_3_1_HEADERS, ch34.TABLE_3_1_ROWS, "3.1", "Minimum and Recommended Hardware Specifications", [1.8, 2.5, 2.8])
        elif sec_num == "3.4":
            add_table(doc, ch34.TABLE_3_2_HEADERS, ch34.TABLE_3_2_ROWS, "3.2", "Software Environment and Technology Stack Specifications", [1.4, 1.8, 1.4, 2.5])
        elif sec_num == "3.5":
            add_figure(doc, f"{FIG_DIR}/fig_arch_block_diagram.png", "System Architecture Block Diagram of CyberSentinel AI", "3.1", 6.2)

    print("Appending Chapter 4...")
    add_chapter_heading(doc, "4", ch34.CH4_TITLE)
    for sec_num, sec_title, sec_body in ch34.CH4_SECTIONS:
        if len(sec_num.split(".")) == 2:
            add_section_heading(doc, sec_num, sec_title)
        else:
            add_subsection_heading(doc, sec_num, sec_title)
        for p_txt in sec_body.split("\n\n"):
            if p_txt.strip():
                add_body_paragraph(doc, p_txt.strip())
        if sec_num == "4.2.5":
            add_table(doc, ch34.TABLE_4_1_HEADERS, ch34.TABLE_4_1_ROWS, "4.1", "Feature Comparison: Conventional Scanners vs CyberSentinel AI", [1.8, 2.6, 2.7])
            add_figure(doc, f"{FIG_DIR}/fig_existing_vs_proposed.png", "Comparison of Conventional Scanners vs CyberSentinel AI Framework", "4.1", 6.2)

    print("Appending Chapter 5...")
    add_chapter_heading(doc, "5", ch5.CH5_TITLE)
    for sec_num, sec_title, sec_body in ch5.CH5_SECTIONS:
        if len(sec_num.split(".")) == 2:
            add_section_heading(doc, sec_num, sec_title)
        else:
            add_subsection_heading(doc, sec_num, sec_title)
        for p_txt in sec_body.split("\n\n"):
            if p_txt.strip():
                add_body_paragraph(doc, p_txt.strip())
        
        if sec_num == "5.1":
            add_figure(doc, f"{FIG_DIR}/fig_arch_block_diagram.png", "High-Level System Architecture and Component Interaction", "5.1", 6.2)
        elif sec_num == "5.2":
            add_figure(doc, f"{FIG_DIR}/fig_use_case_diagram.png", "UML Use Case Diagram of CyberSentinel AI Platform", "5.2", 6.0)
        elif sec_num == "5.3.1":
            add_figure(doc, f"{FIG_DIR}/fig_dfd_level_0.png", "Data Flow Diagram - Level 0 (Context Level Diagram)", "5.3", 5.8)
        elif sec_num == "5.3.2":
            add_figure(doc, f"{FIG_DIR}/fig_dfd_level_1.png", "Data Flow Diagram - Level 1 (Functional Decomposition)", "5.4", 6.2)
        elif sec_num == "5.4":
            add_figure(doc, f"{FIG_DIR}/fig_class_diagram.png", "UML Class Diagram of CyberSentinel AI Assessment Entities", "5.5", 6.2)
        elif sec_num == "5.5.1":
            add_figure(doc, f"{FIG_DIR}/fig_system_flowchart.png", "End-to-End System Flowchart", "5.6", 5.5)
        elif sec_num == "5.6":
            add_figure(doc, f"{FIG_DIR}/fig_sequence_diagram.png", "UML Sequence Diagram of Security Assessment Lifecycle", "5.7", 6.2)

    print("Appending Chapter 6...")
    add_chapter_heading(doc, "6", ch6.CH6_TITLE)
    for sec_num, sec_title, sec_body in ch6.CH6_SECTIONS:
        if len(sec_num.split(".")) == 2:
            add_section_heading(doc, sec_num, sec_title)
        else:
            add_subsection_heading(doc, sec_num, sec_title)
        for p_txt in sec_body.split("\n\n"):
            if p_txt.strip():
                add_body_paragraph(doc, p_txt.strip())
        
        if sec_num == "6.3":
            add_table(doc, ch6.TABLE_6_1_HEADERS, ch6.TABLE_6_1_ROWS, "6.1", "Approved Check Registry Matrix and Evaluated Telemetry", [1.5, 1.6, 1.4, 2.0, 1.0])
            add_figure(doc, f"{FIG_DIR}/fig_code_registry.png", "Implementation Code: Check Registry & Concurrency Controller", "6.1", 6.2)
        elif sec_num == "6.4":
            add_figure(doc, f"{FIG_DIR}/fig_code_safety.png", "Implementation Code: SSRF Defense & IP Scope Guardrails", "6.2", 6.2)

    print("Appending Chapter 7...")
    add_chapter_heading(doc, "7", ch789.CH7_TITLE)
    for sec_num, sec_title, sec_body in ch789.CH7_SECTIONS:
        add_section_heading(doc, sec_num, sec_title)
        for p_txt in sec_body.split("\n\n"):
            if p_txt.strip():
                add_body_paragraph(doc, p_txt.strip())
        if sec_num == "7.1":
            add_table(doc, ch789.TABLE_7_1_HEADERS, ch789.TABLE_7_1_ROWS, "7.1", "Unit Test Cases for Security Inspection Probes & Scoring", [0.9, 1.1, 1.8, 1.8, 1.8, 0.7])
        elif sec_num == "7.2":
            add_table(doc, ch789.TABLE_7_2_HEADERS, ch789.TABLE_7_2_ROWS, "7.2", "Integration Test Results across Internal Component Boundaries", [1.0, 1.4, 1.8, 2.2, 0.7])
        elif sec_num == "7.8":
            add_table(doc, ch789.TABLE_7_4_HEADERS, ch789.TABLE_7_4_ROWS, "7.3", "AI Reasoning Engine Evaluation: Deterministic vs Generative LLM", [1.5, 1.8, 1.8, 1.1])

    print("Appending Chapter 8...")
    add_chapter_heading(doc, "8", ch789.CH8_TITLE)
    for sec_num, sec_title, sec_body in ch789.CH8_SECTIONS:
        add_section_heading(doc, sec_num, sec_title)
        for p_txt in sec_body.split("\n\n"):
            if p_txt.strip():
                add_body_paragraph(doc, p_txt.strip())
        
        if sec_num == "8.2":
            add_figure(doc, f"{FIG_DIR}/fig_results_severity.png", "Distribution of Identified Vulnerability Severities (166 Findings across 31 Targets)", "8.2", 5.8)
        elif sec_num == "8.3":
            add_figure(doc, f"{FIG_DIR}/fig_results_posture.png", "Distribution of Security Posture Scores across 31 Evaluated Targets", "8.3", 5.8)
        elif sec_num == "8.4":
            if os.path.exists(f"{FIG_DIR}/gui_overview.png"):
                add_figure(doc, f"{FIG_DIR}/gui_overview.png", "CyberSentinel AI Overview Web Dashboard Interface", "8.1", 6.2)

    print("Appending Chapter 9...")
    add_chapter_heading(doc, "9", ch789.CH9_TITLE)
    for sec_num, sec_title, sec_body in ch789.CH9_SECTIONS:
        add_section_heading(doc, sec_num, sec_title)
        for p_txt in sec_body.split("\n\n"):
            if p_txt.strip():
                add_body_paragraph(doc, p_txt.strip())

    print("Appending References...")
    doc.add_page_break()
    p_ref = doc.add_paragraph()
    p_ref.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ref.paragraph_format.space_before = Pt(16)
    p_ref.paragraph_format.space_after = Pt(14)
    r_ref = p_ref.add_run("REFERENCES")
    r_ref.font.name = 'Times New Roman'
    r_ref.font.size = Pt(16)
    r_ref.bold = True
    r_ref.font.color.rgb = RGBColor(15, 23, 42)

    for ref_entry in ch789.REFERENCES_LIST:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.left_indent = Inches(0.4)
        p.paragraph_format.first_line_indent = Inches(-0.4)
        r = p.add_run(ref_entry)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(11)

    print(f"Saving intermediate stage to {TEMP_DOCX}...")
    doc.save(TEMP_DOCX)
    print("Stage 1 complete!")

def run_stage_2_zip_patch():
    print("Starting Stage 2: Zip-level patching for headers, footers & page numbers...")
    zin = zipfile.ZipFile(TEMP_DOCX, 'r')
    zout = zipfile.ZipFile(FINAL_DOCX, 'w', compression=zipfile.ZIP_DEFLATED)

    for item in zin.infolist():
        buffer = zin.read(item.filename)
        if item.filename.endswith('.xml'):
            content = buffer.decode('utf-8', errors='ignore')
            
            # 1. Update Header Title
            content = content.replace("TITLE OF THE PROJCT", PROJECT_TITLE_RAW)
            content = content.replace("TITLE OF THE PROJECT", PROJECT_TITLE_RAW)
            content = content.replace("TITLE OF THE PROJCT", PROJECT_TITLE_RAW)
            
            # 2. Update Footer Department & College
            content = content.replace("Dept. of ISE, YIT, Moodbidri", f"{GUIDE_DEPT}, {GUIDE_COLLEGE}")
            content = content.replace("Dept. of ISE, YIT, ", f"{GUIDE_DEPT}, ")
            content = content.replace("Dept. of ISE", GUIDE_DEPT)
            content = content.replace("Moodbidri", "MOODBIDRI")
            
            # 3. Update Guide Name everywhere
            content = content.replace("Prof. Greeshma T R", GUIDE_NAME)
            content = content.replace("Prof. Greeshma T.R", GUIDE_NAME)
            content = content.replace("GUIDE NAME", GUIDE_NAME)
            
            # 4. Clean out artificial page number jump starts
            if item.filename == 'word/document.xml':
                def rep_pgnum(match):
                    val = match.group(0)
                    if 'w:start="1"' in val:
                        return val
                    return re.sub(r'\s*w:start="\d+"', '', val)
                content = re.sub(r'<w:pgNumType[^>]*/>', rep_pgnum, content)

            buffer = content.encode('utf-8')
        zout.writestr(item, buffer)

    zin.close()
    zout.close()
    print(f"Stage 2 complete! Final docx generated at {FINAL_DOCX} ({os.path.getsize(FINAL_DOCX)} bytes)")

    # Copy to Downloads as FINAL_SUBMISSION to avoid lock if user has previous docx open
    downloads_alt = 'C:/Users/ACER/Downloads/PROJECT_REPORT_FINAL_SUBMISSION.docx'
    try:
        with open(FINAL_DOCX, 'rb') as f_src:
            with open(downloads_alt, 'wb') as f_dst:
                f_dst.write(f_src.read())
        print(f"Copied final docx to {downloads_alt}")
    except Exception as e:
        print(f"Could not copy to alt downloads: {e}")

    try:
        with open(FINAL_DOCX, 'rb') as f_src:
            with open(DOWNLOADS_DOCX, 'wb') as f_dst:
                f_dst.write(f_src.read())
        print(f"Copied final docx to {DOWNLOADS_DOCX}")
    except Exception as e:
        print(f"Note: {DOWNLOADS_DOCX} is currently open in Word. It is saved as {FINAL_DOCX} and {downloads_alt}")

if __name__ == '__main__':
    run_stage_1()
    run_stage_2_zip_patch()
    print("ALL FIXES APPLIED SUCCESSFULLY!")
