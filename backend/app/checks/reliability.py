from typing import Dict, Any, List, Tuple

async def run_check_scan_reliability(target_url: str, hostname: str, port: int, execution_context: Dict[str, Any]) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    """
    Check 12: Scan Reliability, Integrity & Scope Verification:
    - Summarizes target responsiveness
    - Audits executed vs planned checks
    - Formulates confidence scoring and testing limitations declaration
    """
    findings = []
    
    total_planned = execution_context.get("total_planned", 12)
    completed_checks = execution_context.get("completed_checks", 0)
    failed_checks = execution_context.get("failed_checks", 0)
    overall_reachability = execution_context.get("reachable", True)

    evidence = {
        "target_url": target_url,
        "hostname": hostname,
        "total_planned_checks": total_planned,
        "completed_checks": completed_checks,
        "failed_or_timed_out_checks": failed_checks,
        "target_reachable": overall_reachability,
        "assessment_methodology": "Passive, non-destructive evidence gathering with rate-limited HTTP/TLS/DNS probes"
    }

    status = "passed"
    if failed_checks > 0:
        status = "warning"
        findings.append({
            "check_id": "CHK_RELIABILITY",
            "title": f"Partial Assessment Coverage ({failed_checks} Checks Incomplete or Timed Out)",
            "description": f"During the assessment, {failed_checks} planned checks encountered network timeouts or socket failures.",
            "severity": "informational",
            "confidence": "high",
            "impact": "Security posture evaluation is based on partial observations; some defenses could not be verified.",
            "likelihood": "low",
            "affected_component": "Assessment Coverage",
            "remediation": "Re-run the assessment when network conditions are stable and verify the target server's responsiveness.",
            "verification_steps": f"ping {hostname} or curl -Iv {target_url}",
            "references": ["https://owasp.org/www-project-web-security-testing-guide/"],
            "raw_evidence": f"Failed checks count: {failed_checks}"
        })

    # Informational finding highlighting scope limitations per project specifications
    findings.append({
        "check_id": "CHK_RELIABILITY",
        "title": "Educational Assessment Scope & Limitations Notice",
        "description": "This automated scan strictly performed safe, passive, authorized reconnaissance (TLS, HTTP headers, cookies, DNS). Destructive tests, injection fuzzing, and credential brute-forcing were intentionally omitted.",
        "severity": "informational",
        "confidence": "high",
        "impact": "Absence of findings does NOT prove complete invulnerability. Deep application logic or authenticated areas were out of scope.",
        "likelihood": "low",
        "affected_component": "Audit Scope Definition",
        "remediation": "Complement automated passive reconnaissance with authorized manual penetration testing and static code analysis (SAST).",
        "verification_steps": "Review security audit policy and threat models.",
        "references": ["https://owasp.org/www-project-top-ten/"],
        "raw_evidence": f"Total checks executed: {completed_checks}/{total_planned}"
    })

    return status, evidence, findings
