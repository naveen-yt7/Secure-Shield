from pydantic import BaseModel, ConfigDict
from typing import List, Optional, Dict, Any
from datetime import datetime

class SecurityFindingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: Optional[int] = None
    rule_id: str
    category: str
    severity: str
    title: str
    description: str
    evidence: str
    score_contribution: int

class ScanResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: Optional[int] = None
    scanner_name: str
    scanner_status: str
    scanner_result: str
    scan_duration_ms: float

class UploadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    original_filename: str
    stored_filename: str
    extension: str
    declared_mime: str
    detected_mime: str
    size_bytes: int
    sha256: str
    magic_signature: Optional[str] = None
    document_category: Optional[str] = "general"
    status: str
    decision: str
    risk_score: int
    severity: str
    storage_zone: str
    is_sanitized: bool
    sanitization_details: Optional[str] = None
    upload_duration_ms: float
    analysis_duration_ms: float
    scan_duration_ms: float
    total_duration_ms: float
    created_at: datetime

class UploadReportResponse(UploadResponse):
    findings: List[SecurityFindingResponse] = []
    scan_results: List[ScanResultResponse] = []
    recommendation: str
    timeline: List[Dict[str, Any]] = []
