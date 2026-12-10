from pydantic import BaseModel, ConfigDict
from typing import List, Dict, Any
from app.schemas.upload import UploadResponse

class DashboardStatsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    total_uploads: int
    safe_count: int
    quarantined_count: int
    blocked_count: int
    critical_count: int
    high_count: int
    medium_count: int
    low_count: int
    avg_processing_time_ms: float
    status_distribution: Dict[str, int]
    severity_distribution: Dict[str, int]
    recent_uploads: List[UploadResponse]


class ThreatEventResponse(BaseModel):
    upload_id: str
    original_filename: str
    extension: str
    detected_mime: str
    risk_score: int
    severity: str
    status: str
    findings_count: int
    primary_threat: str
    timestamp: str

class AuditLogResponse(BaseModel):
    id: int
    action: str
    actor: str
    upload_id: str | None = None
    ip_address: str
    details: str | None = None
    timestamp: str

