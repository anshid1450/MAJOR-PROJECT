import io
import json
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

def generate_assessment_pdf(assessment_data: dict) -> bytes:
    """
    Generates a professional, multi-page cybersecurity assessment PDF report using ReportLab.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    
    # Custom Palette
    c_primary = colors.HexColor("#0B1120")
    c_secondary = colors.HexColor("#1E293B")
    c_accent_blue = colors.HexColor("#2563EB")
    c_accent_cyan = colors.HexColor("#0284C7")
    c_critical = colors.HexColor("#DC2626")
    c_high = colors.HexColor("#EA580C")
    c_medium = colors.HexColor("#D97706")
    c_low = colors.HexColor("#2563EB")
    c_info = colors.HexColor("#475569")
    c_pass = colors.HexColor("#16A34A")

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=c_primary,
        alignment=TA_LEFT
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#64748B")
    )

    section_heading = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=c_accent_blue,
        spaceBefore=12,
        spaceAfter=6
    )

    body_style = ParagraphStyle(
        'ReportBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#1E293B")
    )

    code_style = ParagraphStyle(
        'CodeSnippet',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#0F172A"),
        backColor=colors.HexColor("#F1F5F9"),
        borderPadding=4
    )

    story = []

    # 1. Header Banner
    story.append(Paragraph("CYBERSENTINEL AI", title_style))
    story.append(Paragraph("Automated Cybersecurity Risk Analysis & Technical Security Report", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2, color=c_accent_blue, spaceBefore=8, spaceAfter=14))

    # 2. Meta Information Table
    target_url = assessment_data.get("target_url", "N/A")
    hostname = assessment_data.get("hostname", "N/A")
    ip_addr = assessment_data.get("ip_address", "N/A")
    scan_id = assessment_data.get("id", "N/A")
    score = assessment_data.get("posture_score", 0)
    rating = assessment_data.get("score_rating", "N/A")
    duration = assessment_data.get("duration_seconds", 0)
    created_at = assessment_data.get("created_at", datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"))

    meta_data = [
        [
            Paragraph("<b>Target Domain:</b>", body_style), Paragraph(hostname, body_style),
            Paragraph("<b>Assessment ID:</b>", body_style), Paragraph(scan_id[:13] + "...", body_style)
        ],
        [
            Paragraph("<b>Primary IP:</b>", body_style), Paragraph(ip_addr, body_style),
            Paragraph("<b>Scan Date:</b>", body_style), Paragraph(str(created_at)[:19], body_style)
        ],
        [
            Paragraph("<b>Target URL:</b>", body_style), Paragraph(target_url, body_style),
            Paragraph("<b>Scan Duration:</b>", body_style), Paragraph(f"{duration:.1f} seconds", body_style)
        ]
    ]

    t_meta = Table(meta_data, colWidths=[100, 170, 90, 180])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F8FAFC")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 14))

    # 3. Security Scorecard Card
    crit_c = assessment_data.get("critical_findings_count", 0)
    high_c = assessment_data.get("high_findings_count", 0)
    med_c = assessment_data.get("medium_findings_count", 0)
    low_c = assessment_data.get("low_findings_count", 0)
    info_c = assessment_data.get("info_findings_count", 0)

    score_color = c_pass if score >= 80 else (c_medium if score >= 60 else c_critical)
    score_display = f"<font size='22' color='{score_color.hexval()}'><b>{score} / 100</b></font><br/><font size='10' color='#64748B'>{rating}</font>"

    card_data = [
        [
            Paragraph("<b>POSTURE SCORE</b><br/>" + score_display, ParagraphStyle('ScoreP', parent=body_style, alignment=TA_CENTER)),
            Paragraph(f"<b>CRITICAL</b><br/><font size='16' color='#DC2626'><b>{crit_c}</b></font>", ParagraphStyle('CP', parent=body_style, alignment=TA_CENTER)),
            Paragraph(f"<b>HIGH</b><br/><font size='16' color='#EA580C'><b>{high_c}</b></font>", ParagraphStyle('HP', parent=body_style, alignment=TA_CENTER)),
            Paragraph(f"<b>MEDIUM</b><br/><font size='16' color='#D97706'><b>{med_c}</b></font>", ParagraphStyle('MP', parent=body_style, alignment=TA_CENTER)),
            Paragraph(f"<b>LOW</b><br/><font size='16' color='#2563EB'><b>{low_c}</b></font>", ParagraphStyle('LP', parent=body_style, alignment=TA_CENTER)),
            Paragraph(f"<b>INFO</b><br/><font size='16' color='#475569'><b>{info_c}</b></font>", ParagraphStyle('IP', parent=body_style, alignment=TA_CENTER)),
        ]
    ]
    t_cards = Table(card_data, colWidths=[150, 78, 78, 78, 78, 78])
    t_cards.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F1F5F9")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_cards)
    story.append(Spacer(1, 16))

    # 4. Executive Summary
    story.append(Paragraph("1. Executive Summary & AI Analysis", section_heading))
    ai_summary = assessment_data.get("ai_summary", "No summary available.")
    story.append(Paragraph(ai_summary, body_style))
    story.append(Spacer(1, 8))

    business_impact = assessment_data.get("business_impact", "")
    if business_impact:
        story.append(Paragraph("<b>Business & Compliance Impact:</b>", body_style))
        story.append(Paragraph(business_impact, body_style))
        story.append(Spacer(1, 8))

    remediation_summary = assessment_data.get("remediation_summary", "")
    if remediation_summary:
        story.append(Paragraph("<b>Correlated Findings & Exposure Analysis:</b>", body_style))
        story.append(Paragraph(remediation_summary, body_style))
        story.append(Spacer(1, 12))

    # 5. Prioritized Remediation Roadmap
    roadmap_raw = assessment_data.get("executive_roadmap", "[]")
    try:
        roadmap_items = json.loads(roadmap_raw) if isinstance(roadmap_raw, str) else roadmap_raw
    except Exception:
        roadmap_items = []

    if roadmap_items:
        story.append(Paragraph("2. Strategic Remediation Roadmap", section_heading))
        for idx, item in enumerate(roadmap_items, 1):
            story.append(Paragraph(f"• {item}", body_style))
        story.append(Spacer(1, 14))

    # 6. Detailed Technical Findings
    story.append(Paragraph("3. Detailed Security Findings", section_heading))
    findings = assessment_data.get("findings", [])

    if not findings:
        story.append(Paragraph("No security vulnerabilities or configuration defects detected in this assessment.", body_style))
    else:
        for f in findings:
            sev = f.get("severity", "informational").upper()
            badge_color = "#DC2626" if sev == "CRITICAL" else ("#EA580C" if sev == "HIGH" else ("#D97706" if sev == "MEDIUM" else ("#2563EB" if sev == "LOW" else "#64748B")))
            
            def safe_xml(val: Any) -> str:
                import html
                return html.escape(str(val)) if val else ""

            f_title = safe_xml(f.get("title", "Finding"))
            f_comp = safe_xml(f.get("affected_component", "General"))
            f_conf = safe_xml(f.get("confidence", "High"))
            f_desc = safe_xml(f.get("description", ""))
            f_imp = safe_xml(f.get("impact", ""))
            f_rem = safe_xml(f.get("remediation", ""))
            f_raw = safe_xml(f.get("raw_evidence", ""))
            f_ver = safe_xml(f.get("verification_steps", ""))

            finding_box = [
                [
                    Paragraph(f"<font color='{badge_color}'><b>[{sev}]</b></font> <b>{f_title}</b>", ParagraphStyle('FTitle', parent=body_style, fontSize=11, fontName='Helvetica-Bold')),
                    Paragraph(f"<font color='#64748B'>Component: {f_comp} | Confidence: {f_conf}</font>", ParagraphStyle('FSub', parent=body_style, alignment=TA_RIGHT, fontSize=8.5))
                ],
                [
                    Paragraph(f"<b>Description:</b> {f_desc}", body_style),
                    Paragraph(f"<b>Impact:</b> {f_imp}", body_style)
                ],
                [
                    Paragraph(f"<b>Observed Evidence:</b><br/>{f_raw}", code_style),
                    Paragraph(f"<b>Remediation:</b> {f_rem}<br/><b>Verify:</b> <font name='Courier' size='7.5'>{f_ver}</font>", body_style)
                ]
            ]

            t_finding = Table(finding_box, colWidths=[270, 270])
            t_finding.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#FFFFFF")),
                ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#CBD5E1")),
                ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#F1F5F9")),
                ('SPAN', (0,0), (0,0)),
                ('SPAN', (1,0), (1,0)),
                ('TOPPADDING', (0,0), (-1,-1), 4),
                ('BOTTOMPADDING', (0,0), (-1,-1), 4),
            ]))

            story.append(KeepTogether([t_finding, Spacer(1, 8)]))

    # 7. Audit & Methodology Notice
    story.append(Spacer(1, 14))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1"), spaceBefore=6, spaceAfter=8))
    notice = (
        "<b>Assessment Notice & Methodology:</b> CyberSentinel AI is an Agentic AI-Based Framework for Cybersecurity Risk Analysis "
        "(Final-Year BTech CSE Major Project). This evaluation was conducted using non-intrusive, authorized passive inspections "
        "(TLS certificates, HTTP headers, DNS policies, and RFC specifications). No exploitation, brute-forcing, or denial of service "
        "tests were conducted. Absence of detected vulnerabilities does not guarantee total immunity against zero-day exploits."
    )
    story.append(Paragraph(notice, ParagraphStyle('NoticeP', parent=body_style, fontSize=7.5, textColor=colors.HexColor("#64748B"))))

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
