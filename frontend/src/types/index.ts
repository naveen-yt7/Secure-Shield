export interface SecurityFinding {
  id?: number;
  rule_id: string;
  category: string;
  severity: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  title: string;
  description: string;
  evidence: string;
  score_contribution: number;
}

export interface ScanResult {
  id?: number;
  scanner_name: string;
  scanner_status: 'CLEAN' | 'INFECTED' | 'UNAVAILABLE' | 'ERROR';
  scanner_result: string;
  scan_duration_ms: number;
}

export interface TimelineStage {
  stage: string;
  action: string;
  status: string;
  duration_ms: number;
}

export interface UploadResponse {
  id: string;
  original_filename: string;
  stored_filename: string;
  extension: string;
  declared_mime: string;
  detected_mime: string;
  size_bytes: number;
  sha256: string;
  magic_signature?: string;
  document_category?: string;
  status: 'SAFE' | 'QUARANTINED' | 'BLOCKED' | 'REJECTED';
  decision: 'ALLOW' | 'QUARANTINE' | 'BLOCK' | 'REJECT';
  risk_score: number;
  severity: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  storage_zone: 'quarantine' | 'trusted' | 'rejected';
  is_sanitized: boolean;
  sanitization_details?: string;
  upload_duration_ms: number;
  analysis_duration_ms: number;
  scan_duration_ms: number;
  total_duration_ms: number;
  created_at: string;
}

export interface UploadReportResponse extends UploadResponse {
  findings: SecurityFinding[];
  scan_results: ScanResult[];
  recommendation: string;
  timeline: TimelineStage[];
}

export interface DashboardStats {
  total_uploads: number;
  safe_count: number;
  quarantined_count: number;
  blocked_count: number;
  critical_count: number;
  high_count: number;
  medium_count: number;
  low_count: number;
  avg_processing_time_ms: number;
  status_distribution: Record<string, number>;
  severity_distribution: Record<string, number>;
  recent_uploads: UploadResponse[];
}

export interface ThreatEvent {
  upload_id: string;
  original_filename: string;
  extension: string;
  detected_mime: string;
  risk_score: number;
  severity: string;
  status: string;
  findings_count: number;
  primary_threat: string;
  timestamp: string;
}

export interface AuditLog {
  id: number;
  action: string;
  actor: string;
  upload_id?: string;
  ip_address: string;
  details?: string;
  timestamp: string;
}

export interface TestFixture {
  name: string;
  path: string;
  label: string;
  type: string;
  category: string;
  description: string;
  expected_decision: string;
  expected_status: string;
  expected_risk: string;
  expected_storage: string;
}

export interface DemoRunResult {
  test_id: string;
  test_name: string;
  fixture_label: string;
  expected_decision: string;
  expected_status: string;
  expected_risk: string;
  expected_storage: string;
  actual_decision: string;
  actual_status: string;
  actual_risk_score: number;
  actual_severity: string;
  actual_storage_zone: string;
  perimeter_rejected: boolean;
  rejection_reason?: string;
  is_match: boolean;
  report?: UploadReportResponse;
}

export interface ScannerStatus {
  antivirus_service: string;
  is_connected: boolean;
  clamav_host: string;
  status_label: string;
  active_engine: string;
  zero_trust_status: string;
}
