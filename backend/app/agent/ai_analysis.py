import json
import httpx
from typing import List, Dict, Any
from backend.app.core.config import settings
from backend.app.schemas import AIAnalysisOutput

def generate_deterministic_analysis(hostname: str, findings: List[Dict[str, Any]], posture_score: int, score_rating: str) -> AIAnalysisOutput:
    """
    Built-in deterministic correlation engine.
    Used when no external LLM API key is configured or as fallback.
    Produces accurate, structured, and insightful risk analysis from actual evidence.
    """
    crit_findings = [f for f in findings if f.get("severity") == "critical"]
    high_findings = [f for f in findings if f.get("severity") == "high"]
    med_findings = [f for f in findings if f.get("severity") == "medium"]
    low_findings = [f for f in findings if f.get("severity") == "low"]

    # 1. Executive Summary
    if posture_score >= 85:
        summary = (
            f"Assessment of {hostname} indicates a robust baseline security posture ({posture_score}/100, {score_rating}). "
            f"The service enforces foundational transport encryption, though minor configuration hardening opportunities were identified."
        )
    elif posture_score >= 60:
        summary = (
            f"Security evaluation of {hostname} revealed moderate exposure ({posture_score}/100, {score_rating}). "
            f"While the perimeter responds securely to baseline requests, missing defensive headers and domain controls reduce defense-in-depth resilience."
        )
    else:
        summary = (
            f"Critical security findings were identified during the assessment of {hostname} ({posture_score}/100, {score_rating}). "
            f"Immediate remediation is required to address transport layer risks and unmitigated attack vectors."
        )

    # 2. Correlated Findings Overview
    correlated_themes = []
    finding_titles = [f.get("title", "") for f in findings]
    
    # Check SQL Injection compound risk
    has_sqli = any("SQL Injection" in t for t in finding_titles)
    has_banner = any("Server" in t or "Banner" in t for t in finding_titles)
    if has_sqli:
        if has_banner:
            correlated_themes.append(
                "Critical Injection & Footprinting Correlation: Active SQL injection combined with disclosed server software banners provides adversaries with both the entry vector and version-specific syntax details to optimize data exfiltration."
            )
        else:
            correlated_themes.append(
                "Data Integrity Criticality: SQL injection vulnerabilities permit direct execution of unauthorized queries against backend persistent stores, bypassing standard authorization controls."
            )

    # Check client-side injection correlation
    has_xss = any("XSS" in t or "Cross-Site Scripting" in t for t in finding_titles)
    has_csp_issue = any("Content-Security-Policy" in t or "CSP" in t for t in finding_titles)
    has_xfo_issue = any("Clickjacking" in t or "X-Frame-Options" in t for t in finding_titles)
    has_cookie_issue = any("Cookie" in t for t in finding_titles)
    if has_xss and (has_csp_issue or has_cookie_issue):
        correlated_themes.append(
            "Full Session Takeover Chain: The combination of reflected Cross-Site Scripting (XSS) with permissive/absent CSP and non-HttpOnly cookies escalates script injection into catastrophic session credential exfiltration."
        )
    elif has_csp_issue and (has_xfo_issue or has_cookie_issue):
        correlated_themes.append(
            "Client-Side Exposure Correlation: The combination of missing or permissive CSP with unprotected cookies increases the severity of client-side script flaws."
        )

    # Check CSRF + Cookie correlation
    has_csrf = any("CSRF" in t or "Cross-Site Request Forgery" in t for t in finding_titles)
    if has_csrf and has_cookie_issue:
        correlated_themes.append(
            "Cross-Origin Transaction Risk: Unprotected HTML forms paired with cookies lacking SameSite=Strict/Lax expose authenticated users to unauthorized one-click state modifications."
        )

    # Check Path Traversal + Sensitive Files correlation
    has_traversal = any("Path Traversal" in t for t in finding_titles)
    has_exposed_files = any("Exposed Sensitive File" in t or "Directory Listing" in t for t in finding_titles)
    if has_traversal or has_exposed_files:
        correlated_themes.append(
            "Filesystem & Artifact Exposure: Insecure path resolution and publicly accessible configuration files allow unauthorized reconnaissance of server environment variables, source code, and secrets."
        )

    # Check Network / Database Exposure correlation
    has_db_exposure = any("Database" in t or "Redis" in t or "MySQL" in t for t in finding_titles)
    if has_db_exposure:
        correlated_themes.append(
            "Perimeter Breach Risk: Directly exposed database or in-memory cache services provide an unsegmented network attack surface, bypassing web application firewalls."
        )

    # Check transport correlation
    has_redirect_issue = any("Redirect" in t for t in finding_titles)
    has_hsts_issue = any("HSTS" in t for t in finding_titles)
    if has_redirect_issue and has_hsts_issue:
        correlated_themes.append(
            "Transport Downgrade Correlation: Lack of both HSTS and enforced port 80 redirection enables SSL-stripping and network man-in-the-middle attacks."
        )

    # Check DNS / Email correlation
    has_spf_issue = any("SPF" in t for t in finding_titles)
    has_dmarc_issue = any("DMARC" in t for t in finding_titles)
    if has_spf_issue or has_dmarc_issue:
        correlated_themes.append(
            "Brand & Domain Impersonation: Insufficient email anti-spoofing controls (SPF/DMARC) allow third parties to forge corporate communications targeting customers and employees."
        )

    if not correlated_themes:
        correlated_themes.append("No compound cross-vector risk correlations detected among the observed findings.")

    correlated_text = " \n\n".join(correlated_themes)


    # 3. Business Impact
    business_impact = (
        f"For {hostname}, identified weaknesses could result in customer trust erosion, regulatory scrutiny "
        f"(e.g., GDPR Article 32, PCI-DSS Requirement 4 regarding encryption and integrity), and heightened vulnerability "
        f"to phishing and unauthorized session capture. Remediating high-priority items directly safeguards brand reputation."
    )

    # 4. Remediation Roadmap
    roadmap = []
    if crit_findings:
        for f in crit_findings:
            roadmap.append(f"[IMMEDIATE - Phase 1]: {f['title']} -> {f['remediation']}")
    if high_findings:
        for f in high_findings:
            roadmap.append(f"[HIGH PRIORITY - Phase 2]: {f['title']} -> {f['remediation']}")
    if med_findings:
        for f in med_findings:
            roadmap.append(f"[MEDIUM - Phase 3]: {f['title']} -> {f['remediation']}")
    if low_findings:
        for f in low_findings:
            roadmap.append(f"[LOW / HARDENING - Phase 4]: {f['title']} -> {f['remediation']}")

    if not roadmap:
        roadmap.append("Maintain existing security posture; review scheduled certificate renewals periodically.")

    limitations = (
        "Analysis engine: CyberSentinel Deterministic Heuristic Correlation Engine. "
        "Observations are derived solely from verified external responses. "
        "Scope was restricted to safe non-destructive checks; application authentication and database layers were not subjected to intrusive tests."
    )

    return AIAnalysisOutput(
        executive_summary=summary,
        business_impact=business_impact,
        correlated_findings_overview=correlated_text,
        remediation_roadmap=roadmap[:8],
        limitations_and_prerequisites=limitations
    )


async def analyze_assessment_findings(
    hostname: str,
    findings: List[Dict[str, Any]],
    posture_score: int,
    score_rating: str
) -> AIAnalysisOutput:
    """
    Performs AI correlation and risk explanation.
    Uses configured LLM if API key exists; otherwise gracefully invokes deterministic engine.
    """
    # 1. Check if Gemini API is available
    if settings.GEMINI_API_KEY and settings.LLM_PROVIDER in ("gemini", "auto"):
        try:
            prompt = (
                f"You are CyberSentinel AI risk auditor. Analyze findings for {hostname}. "
                f"Score: {posture_score}/100 ({score_rating}).\n"
                f"Findings:\n{json.dumps([{'title': f['title'], 'severity': f['severity']} for f in findings[:10]], indent=1)}\n\n"
                f"Respond with valid JSON: executive_summary (str), business_impact (str), "
                f"correlated_findings_overview (str), remediation_roadmap (list of strings), limitations_and_prerequisites (str)."
            )

            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={settings.GEMINI_API_KEY}"
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "response_mime_type": "application/json",
                    "maxOutputTokens": 800,
                    "temperature": 0.2
                }
            }
            async with httpx.AsyncClient(timeout=4.0) as client:
                res = await client.post(url, json=payload)
                if res.status_code == 200:
                    data = res.json()
                    raw_text = data["candidates"][0]["content"]["parts"][0]["text"]
                    parsed = json.loads(raw_text)
                    return AIAnalysisOutput(**parsed)
        except Exception:
            # Fallback instantly to local deterministic engine (< 1ms)
            pass

    # 2. Check OpenAI API if configured
    if settings.OPENAI_API_KEY and settings.LLM_PROVIDER in ("openai", "auto"):
        try:
            prompt = (
                f"Analyze verified security findings for {hostname} (Score: {posture_score}/100, {score_rating}).\n"
                f"Findings:\n{json.dumps([{'title': f['title'], 'severity': f['severity']} for f in findings[:10]], indent=1)}"
            )
            async with httpx.AsyncClient(timeout=4.0) as client:
                res = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {settings.OPENAI_API_KEY}"},
                    json={
                        "model": "gpt-4o-mini",
                        "response_format": {"type": "json_object"},
                        "max_tokens": 800,
                        "messages": [
                            {"role": "system", "content": "You are a cybersecurity auditor. Return JSON with keys: executive_summary, business_impact, correlated_findings_overview, remediation_roadmap (array of strings), limitations_and_prerequisites."},
                            {"role": "user", "content": prompt}
                        ]
                    }
                )
                if res.status_code == 200:
                    data = res.json()
                    content = data["choices"][0]["message"]["content"]
                    parsed = json.loads(content)
                    return AIAnalysisOutput(**parsed)
        except Exception:
            pass

    # Default: Transparent, deterministic analysis engine
    return generate_deterministic_analysis(hostname, findings, posture_score, score_rating)
