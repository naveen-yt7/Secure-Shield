import os
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, Request, status
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.config import settings
from app.core.database import get_db
from app.models.upload import Upload
from app.models.user import User
from app.models.audit_log import AuditLog
from app.schemas.upload import UploadResponse, UploadReportResponse, SecurityFindingResponse, ScanResultResponse
from app.services.gateway import ZeroTrustGatewayService
from app.storage.manager import StorageManager
from app.api.auth import get_current_user

router = APIRouter(prefix="/uploads", tags=["Upload Gateway"])

@router.post("", response_model=UploadReportResponse)
async def upload_file(
    request: Request,
    file: UploadFile = File(...),
    document_category: str = Form("general"),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    """
    Zero-Trust File Upload Endpoint.
    Every uploaded file is treated as UNTRUSTED and routed through quarantine,
    multi-stage identity/structural checks, risk engine, and sanitization.
    """
    client_ip = request.client.host if request.client else "127.0.0.1"
    actor_name = current_user.email if current_user else "anonymous_applicant"
    user_id = current_user.id if current_user else None

    # Read uploaded bytes
    try:
        file_bytes = await file.read()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to read upload byte stream: {str(e)}"
        )

    # Perimeter check: Size limit
    if len(file_bytes) > settings.MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Upload size ({len(file_bytes)} bytes) exceeds the maximum allowed limit of {settings.MAX_FILE_SIZE_BYTES} bytes (10 MB)."
        )

    if len(file_bytes) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Empty file upload detected (0 bytes)."
        )

    original_filename = file.filename or "upload.bin"
    declared_mime = file.content_type or "application/octet-stream"

    # Process through Zero-Trust Gateway
    upload_record: Upload = ZeroTrustGatewayService.process_upload(
        db=db,
        file_bytes=file_bytes,
        original_filename=original_filename,
        declared_mime=declared_mime,
        document_category=document_category,
        user_id=user_id,
        ip_address=client_ip,
        actor_name=actor_name
    )

    # Construct explainable report response
    return build_report_response(upload_record)

@router.get("/{upload_id}", response_model=UploadResponse)
def get_upload(upload_id: str, db: Session = Depends(get_db)):
    upload = db.query(Upload).filter(Upload.id == upload_id).first()
    if not upload:
        raise HTTPException(status_code=404, detail="Upload record not found.")
    return upload

@router.get("/{upload_id}/report", response_model=UploadReportResponse)
def get_upload_report(upload_id: str, db: Session = Depends(get_db)):
    upload = db.query(Upload).filter(Upload.id == upload_id).first()
    if not upload:
        raise HTTPException(status_code=404, detail="Upload record not found.")
    return build_report_response(upload)

@router.get("/{upload_id}/download")
def download_file(
    upload_id: str, 
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    upload = db.query(Upload).filter(Upload.id == upload_id).first()
    if not upload:
        raise HTTPException(status_code=404, detail="Upload record not found.")

    if upload.storage_zone == "trusted":
        # Safe verified file
        file_path = StorageManager.get_trusted_path(upload.stored_filename)
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="Physical file missing from trusted storage.")
        return FileResponse(
            path=str(file_path),
            filename=upload.original_filename,
            media_type=upload.detected_mime
        )
    else:
        # File is quarantined - requires admin or analyst privilege
        if not current_user or current_user.role not in ["admin", "analyst"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Forbidden: Downloading quarantined files requires SOC Administrator or Analyst authorization."
            )
        file_path = StorageManager.get_quarantine_path(upload.stored_filename)
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="Physical file missing from quarantine storage.")
        return FileResponse(
            path=str(file_path),
            filename=f"QUARANTINED_{upload.original_filename}",
            media_type="application/octet-stream"
        )

def build_report_response(upload: Upload) -> UploadReportResponse:
    # Build findings list
    findings_list = [
        SecurityFindingResponse(
            id=f.id,
            rule_id=f.rule_id,
            category=f.category,
            severity=f.severity,
            title=f.title,
            description=f.description,
            evidence=f.evidence,
            score_contribution=f.score_contribution
        ) for f in upload.security_findings
    ]

    # Build scan results list
    scans_list = [
        ScanResultResponse(
            id=s.id,
            scanner_name=s.scanner_name,
            scanner_status=s.scanner_status,
            scanner_result=s.scanner_result,
            scan_duration_ms=s.scan_duration_ms
        ) for s in upload.scan_results
    ]

    # Build forensic timeline
    timeline = [
        {"stage": "Perimeter Intake", "action": "Upload payload received via API", "status": "COMPLETED", "duration_ms": upload.upload_duration_ms},
        {"stage": "Quarantine Allocation", "action": f"Stored in quarantine under UUID {upload.stored_filename}", "status": "COMPLETED", "duration_ms": 0.5},
        {"stage": "Identity Cross-Check", "action": f"Validated extension '{upload.extension}' vs signature '{upload.magic_signature}'", "status": "COMPLETED", "duration_ms": upload.analysis_duration_ms},
        {"stage": "Malware & Signature Scan", "action": scans_list[0].scanner_result if scans_list else "Scanner evaluated", "status": scans_list[0].scanner_status if scans_list else "COMPLETED", "duration_ms": upload.scan_duration_ms},
        {"stage": "Zero-Trust Risk Engine", "action": f"Score calculated: {upload.risk_score}/100 ({upload.severity})", "status": "COMPLETED", "duration_ms": 0.2},
        {"stage": "Policy Enforcement", "action": f"Decision: {upload.decision} -> Stored in {upload.storage_zone.upper()}", "status": "COMPLETED", "duration_ms": 0.2}
    ]

    if upload.is_sanitized:
        timeline.append({
            "stage": "Sanitization",
            "action": upload.sanitization_details or "Sanitization applied",
            "status": "APPLIED",
            "duration_ms": 1.5
        })

    # Recommendation
    if upload.severity == "CRITICAL":
        rec = "CRITICAL THREAT DETECTED: Isolate in quarantine immediately and alert SOC team. Do not allow file into trusted storage."
    elif upload.severity == "HIGH":
        rec = "HIGH RISK DETECTED: File failed identity or structural integrity checks. Isolated in quarantine storage."
    elif upload.severity == "MEDIUM":
        rec = "SUSPICIOUS CHARACTERISTICS: Retained in quarantine storage for security administrator review."
    else:
        rec = "VERIFIED SAFE: File passed all Zero-Trust validations. Verified copy available in trusted storage."

    return UploadReportResponse(
        id=upload.id,
        original_filename=upload.original_filename,
        stored_filename=upload.stored_filename,
        extension=upload.extension,
        declared_mime=upload.declared_mime,
        detected_mime=upload.detected_mime,
        size_bytes=upload.size_bytes,
        sha256=upload.sha256,
        magic_signature=upload.magic_signature,
        document_category=upload.document_category,
        status=upload.status,
        decision=upload.decision,
        risk_score=upload.risk_score,
        severity=upload.severity,
        storage_zone=upload.storage_zone,
        is_sanitized=upload.is_sanitized,
        sanitization_details=upload.sanitization_details,
        upload_duration_ms=upload.upload_duration_ms,
        analysis_duration_ms=upload.analysis_duration_ms,
        scan_duration_ms=upload.scan_duration_ms,
        total_duration_ms=upload.total_duration_ms,
        created_at=upload.created_at,
        findings=findings_list,
        scan_results=scans_list,
        recommendation=rec,
        timeline=timeline
    )

