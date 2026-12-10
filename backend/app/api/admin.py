from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional

from app.core.database import get_db
from app.models.upload import Upload
from app.models.security_finding import SecurityFinding
from app.models.audit_log import AuditLog
from app.models.user import User
from app.schemas.admin import DashboardStatsResponse, ThreatEventResponse, AuditLogResponse
from app.schemas.upload import UploadResponse
from app.storage.manager import StorageManager
from app.api.auth import require_admin, get_current_user

router = APIRouter(prefix="/admin", tags=["Admin SOC Dashboard"])


def _get_admin_actor(db: Session, current_user: Optional[User] = None) -> str:
    """Get admin actor name - uses authenticated user if available, otherwise falls back to default admin."""
    if current_user:
        return current_user.email
    # Fallback: use default admin for demo convenience
    admin = db.query(User).filter(User.role == "admin").first()
    return admin.email if admin else "soc_administrator"


# ──────────────────────────────────────────────
# READ-ONLY ENDPOINTS (No authentication required)
# These allow the dashboard to load data without login
# ──────────────────────────────────────────────

@router.get("/dashboard", response_model=DashboardStatsResponse)
def get_dashboard_stats(
    db: Session = Depends(get_db),
):
    total = db.query(Upload).count()
    safe = db.query(Upload).filter(Upload.status == "SAFE").count()
    quarantined = db.query(Upload).filter(Upload.status == "QUARANTINED").count()
    blocked = db.query(Upload).filter(Upload.status == "BLOCKED").count()
    
    critical = db.query(Upload).filter(Upload.severity == "CRITICAL").count()
    high = db.query(Upload).filter(Upload.severity == "HIGH").count()
    medium = db.query(Upload).filter(Upload.severity == "MEDIUM").count()
    low = db.query(Upload).filter(Upload.severity == "LOW").count()
    
    avg_time = db.query(func.avg(Upload.total_duration_ms)).scalar() or 0.0
    
    status_dist = {
        "SAFE": safe,
        "QUARANTINED": quarantined,
        "BLOCKED": blocked
    }
    
    severity_dist = {
        "LOW": low,
        "MEDIUM": medium,
        "HIGH": high,
        "CRITICAL": critical
    }
    
    recent = db.query(Upload).order_by(desc(Upload.created_at)).limit(25).all()
    
    return DashboardStatsResponse(
        total_uploads=total,
        safe_count=safe,
        quarantined_count=quarantined,
        blocked_count=blocked,
        critical_count=critical,
        high_count=high,
        medium_count=medium,
        low_count=low,
        avg_processing_time_ms=round(avg_time, 2),
        status_distribution=status_dist,
        severity_distribution=severity_dist,
        recent_uploads=recent
    )

@router.get("/threats", response_model=List[ThreatEventResponse])
def get_threats(
    severity: Optional[str] = None,
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(Upload).filter(Upload.status.in_(["QUARANTINED", "BLOCKED"]))
    if severity:
        query = query.filter(Upload.severity == severity.upper())
    
    uploads = query.order_by(desc(Upload.created_at)).limit(limit).all()
    
    events = []
    for u in uploads:
        findings_count = len(u.security_findings)
        primary_threat = u.security_findings[0].title if u.security_findings else "Unspecified anomaly"
        events.append(ThreatEventResponse(
            upload_id=u.id,
            original_filename=u.original_filename,
            extension=u.extension,
            detected_mime=u.detected_mime,
            risk_score=u.risk_score,
            severity=u.severity,
            status=u.status,
            findings_count=findings_count,
            primary_threat=primary_threat,
            timestamp=u.created_at.strftime("%Y-%m-%d %H:%M:%S")
        ))
    return events

@router.get("/audit-logs", response_model=List[AuditLogResponse])
def get_audit_logs(
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
):
    logs = db.query(AuditLog).order_by(desc(AuditLog.timestamp)).limit(limit).all()
    return [
        AuditLogResponse(
            id=l.id,
            action=l.action,
            actor=l.actor,
            upload_id=l.upload_id,
            ip_address=l.ip_address,
            details=l.details,
            timestamp=l.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        ) for l in logs
    ]


# ──────────────────────────────────────────────
# WRITE ENDPOINTS (Auth optional for demo, uses fallback admin)
# ──────────────────────────────────────────────

@router.post("/uploads/{upload_id}/quarantine")
def force_quarantine(
    upload_id: str, 
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    upload = db.query(Upload).filter(Upload.id == upload_id).first()
    if not upload:
        raise HTTPException(status_code=404, detail="Upload record not found.")
    
    actor = _get_admin_actor(db, current_user)
    
    # Remove from trusted storage if previously promoted
    StorageManager.delete_trusted_file(upload.stored_filename)
    
    upload.status = "QUARANTINED"
    upload.storage_zone = "quarantine"
    
    # Audit log
    audit = AuditLog(
        upload_id=upload.id,
        action="ADMIN_FORCE_QUARANTINE",
        actor=actor,
        details=f"Administrator '{actor}' manually forced quarantine for upload '{upload.original_filename}'."
    )
    db.add(audit)
    db.commit()
    return {"message": f"Upload {upload_id} moved to quarantine."}

@router.post("/uploads/{upload_id}/release")
def release_to_trusted(
    upload_id: str, 
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    upload = db.query(Upload).filter(Upload.id == upload_id).first()
    if not upload:
        raise HTTPException(status_code=404, detail="Upload record not found.")
    
    actor = _get_admin_actor(db, current_user)
    
    # Promote physical file
    StorageManager.promote_to_trusted(upload.stored_filename)
    upload.status = "SAFE"
    upload.storage_zone = "trusted"
    
    # Audit log
    audit = AuditLog(
        upload_id=upload.id,
        action="ADMIN_RELEASE_OVERRIDE",
        actor=actor,
        details=f"Administrator '{actor}' authorized manual release of '{upload.original_filename}' into trusted storage."
    )
    db.add(audit)
    db.commit()
    return {"message": f"Upload {upload_id} released to trusted storage."}

@router.delete("/uploads/{upload_id}")
def delete_upload(
    upload_id: str, 
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    upload = db.query(Upload).filter(Upload.id == upload_id).first()
    if not upload:
        raise HTTPException(status_code=404, detail="Upload record not found.")
    
    actor = _get_admin_actor(db, current_user)
    
    # Remove physical files
    StorageManager.delete_quarantine_file(upload.stored_filename)
    StorageManager.delete_trusted_file(upload.stored_filename)
    
    # Audit log before deletion
    audit = AuditLog(
        action="ADMIN_DELETE_ITEM",
        actor=actor,
        details=f"Administrator '{actor}' permanently deleted upload record and binary for '{upload.original_filename}' ({upload.id})."
    )
    db.add(audit)
    db.delete(upload)
    db.commit()
    return {"message": f"Upload {upload_id} and physical binary deleted successfully."}

