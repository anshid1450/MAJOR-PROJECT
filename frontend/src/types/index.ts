export type Severity = 'critical' | 'high' | 'medium' | 'low' | 'informational';
export type AssessmentStatus = 'queued' | 'validating' | 'running' | 'analyzing' | 'generating_report' | 'completed' | 'completed_with_errors' | 'failed' | 'cancelled';

export interface Finding {
  id: string;
  check_id: string;
  title: string;
  description: string;
  severity: Severity;
  confidence: 'high' | 'medium' | 'low';
  impact: string;
  likelihood: string;
  affected_component: string;
  remediation: string;
  verification_steps: string;
  references: string[];
  raw_evidence: string;
  first_detected: string;
}

export interface CheckResult {
  id?: number;
  check_id: string;
  check_name: string;
  status: 'passed' | 'warning' | 'failed' | 'skipped' | 'error';
  execution_time_ms: number;
  details: string;
  evidence_json: string;
}

export interface AssessmentSummary {
  id: string;
  target_url: string;
  hostname: string;
  profile: 'quick' | 'standard' | 'extended';
  status: AssessmentStatus;
  posture_score: number;
  score_rating: string;
  critical_findings_count: number;
  high_findings_count: number;
  medium_findings_count: number;
  low_findings_count: number;
  info_findings_count: number;
  start_time: string;
  duration_seconds: number;
}

export interface AssessmentDetail extends AssessmentSummary {
  ip_address: string;
  total_checks: number;
  passed_checks: number;
  warning_checks: number;
  failed_checks: number;
  end_time?: string;
  authorized: boolean;
  ai_summary: string;
  business_impact: string;
  remediation_summary: string;
  executive_roadmap: string;
  error_message: string;
  created_at: string;
  check_results: CheckResult[];
  findings: Finding[];
}

export interface DashboardStats {
  total_assessments: number;
  total_findings: number;
  critical_and_high_findings: number;
  unique_websites_assessed: number;
  average_posture_score: number;
  recent_assessments: AssessmentSummary[];
  severity_distribution: Record<string, number>;
  check_status_distribution: Record<string, number>;
}

export interface ApprovedCheckMeta {
  check_id: string;
  name: string;
  description: string;
  category: string;
  profiles: string[];
  timeout_seconds: number;
}

export interface RuntimeSettings {
  app_name: string;
  version: string;
  llm_provider: string;
  has_gemini_key: boolean;
  has_openai_key: boolean;
  max_concurrent_checks: number;
  default_timeout_seconds: number;
  allow_local_targets: boolean;
}
