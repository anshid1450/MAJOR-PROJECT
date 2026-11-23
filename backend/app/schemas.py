from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class AssessmentCreateRequest(BaseModel):
    url: str = Field(..., description="Target website URL to assess (e.g. https://example.com)")
    authorized: bool = Field(..., description="Mandatory confirmation of authorization/ownership")
    profile: str = Field(default="standard", description="Assessment profile: 'quick', 'standard', 'extended', or 'vulnerability_full'")
    categories: Optional[List[str]] = Field(default=None, description="Optional custom category allowlist")
    active_tests_approved: bool = Field(default=False, description="Explicit approval for active non-destructive vulnerability probing")
    allow_local_scope: bool = Field(default=False, description="Explicit authorization for local / private testbeds")

class CheckResultSchema(BaseModel):
    id: Optional[int] = None
    check_id: str
    check_name: str
    status: str
    execution_time_ms: float
    details: str
    evidence_json: str

    class Config:
        from_attributes = True

class FindingSchema(BaseModel):
    id: str
    check_id: str
    title: str
    description: str
    severity: str
    confidence: str
    impact: str
    likelihood: str
    affected_component: str
    remediation: str
    verification_steps: str
    references: List[str] = []
    raw_evidence: str
    first_detected: datetime

    class Config:
        from_attributes = True

class AssessmentDetailSchema(BaseModel):
    id: str
    target_url: str
    hostname: str
    ip_address: str
    profile: str
    status: str
    posture_score: int
    score_rating: str
    total_checks: int
    passed_checks: int
    warning_checks: int
    failed_checks: int
    critical_findings_count: int
    high_findings_count: int
    medium_findings_count: int
    low_findings_count: int
    info_findings_count: int
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_seconds: float
    authorized: bool
    active_tests_approved: bool = False
    allow_local_scope: bool = False

    ai_summary: str
    business_impact: str
    remediation_summary: str
    executive_roadmap: str
    error_message: str
    created_at: datetime
    check_results: List[CheckResultSchema] = []
    findings: List[FindingSchema] = []

    class Config:
        from_attributes = True

class AssessmentSummarySchema(BaseModel):
    id: str
    target_url: str
    hostname: str
    profile: str
    status: str
    posture_score: int
    score_rating: str
    critical_findings_count: int
    high_findings_count: int
    medium_findings_count: int
    low_findings_count: int
    info_findings_count: int
    start_time: datetime
    duration_seconds: float

    class Config:
        from_attributes = True

class DashboardStatsSchema(BaseModel):
    total_assessments: int
    total_findings: int
    critical_and_high_findings: int
    unique_websites_assessed: int
    average_posture_score: float
    recent_assessments: List[AssessmentSummarySchema]
    severity_distribution: Dict[str, int]
    check_status_distribution: Dict[str, int]

class AIAnalysisOutput(BaseModel):
    executive_summary: str
    business_impact: str
    correlated_findings_overview: str
    remediation_roadmap: List[str]
    limitations_and_prerequisites: str
