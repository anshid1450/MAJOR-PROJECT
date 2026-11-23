from typing import List, Dict, Any

class ScoringResult:
    def __init__(
        self,
        posture_score: int,
        score_rating: str,
        critical_count: int,
        high_count: int,
        medium_count: int,
        low_count: int,
        info_count: int,
        total_findings: int,
        scoring_rationale: str
    ):
        self.posture_score = posture_score
        self.score_rating = score_rating
        self.critical_count = critical_count
        self.high_count = high_count
        self.medium_count = medium_count
        self.low_count = low_count
        self.info_count = info_count
        self.total_findings = total_findings
        self.scoring_rationale = scoring_rationale

def calculate_posture_score(findings: List[Dict[str, Any]]) -> ScoringResult:
    """
    Computes a transparent, deterministic security posture score (0 - 100).
    Base score starts at 100, penalized systematically by finding severity.
    """
    crit = 0
    high = 0
    med = 0
    low = 0
    info = 0

    for f in findings:
        sev = f.get("severity", "").lower()
        if sev == "critical":
            crit += 1
        elif sev == "high":
            high += 1
        elif sev == "medium":
            med += 1
        elif sev == "low":
            low += 1
        elif sev == "informational":
            info += 1

    # Penalty calculation
    deductions = (crit * 25) + (high * 15) + (med * 7) + (low * 3)
    raw_score = 100 - deductions
    score = max(0, min(100, raw_score))

    if score >= 90:
        rating = "Exceptional Posture"
    elif score >= 75:
        rating = "Good Posture"
    elif score >= 60:
        rating = "Needs Attention"
    elif score >= 40:
        rating = "High Risk"
    else:
        rating = "Critical Risk"

    rationale = (
        f"Base score: 100. Deductions applied: Critical (-{crit * 25}), High (-{high * 15}), "
        f"Medium (-{med * 7}), Low (-{low * 3}). Final calculated posture score: {score}/100 ({rating}). "
        f"Note: This is a project-specific heuristic security score for assessment guidance, not an official CVSS or certification guarantee."
    )

    return ScoringResult(
        posture_score=score,
        score_rating=rating,
        critical_count=crit,
        high_count=high,
        medium_count=med,
        low_count=low,
        info_count=info,
        total_findings=len(findings),
        scoring_rationale=rationale
    )
