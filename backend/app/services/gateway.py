import time
from sqlalchemy.orm import Session
from typing import Dict, Any, Optional

from app.models.upload import Upload
from app.models.security_finding import SecurityFinding
from app.models.scan_result import ScanResult
from app.models.audit_log import AuditLog
from app.analyzers.pipeline import SecurityPipeline, SecurityPipelineResult
from app.storage.manager import StorageManager

class ZeroTrustGatewayService:
    """
    Core Zero-Trust Gateway Service.
    Enforces security boundary, pipeline execution, and persistent database audit trails.
    """

    @classmethod
    def process_upload(
        cls,
        db: Session,
        file_bytes: bytes,
        original_filename: str,
        declared_mime: str,
        document_category: str = "general",
        user_id: Optional[int] = None,
        ip_address: str = "127.0.0.1",
        actor_name: str = "gateway_client"
    ) -> Upload:
        upload_start = time.perf_counter()
        
        # Initial size check
        size_bytes = len(file_bytes)
        
        # Log Audit: Upload Initiated
        audit_start = AuditLog(
            user_id=user_id,
            action="UPLOAD_RECEIVED",
            actor=actor_name,
            ip_address=ip_address,
            details=f"Received upload request for '{original_filename}' ({size_bytes} bytes). Sending to quarantine."
        )
        db.add(audit_start)
        db.flush()

        upload_time_ms = round((time.perf_counter() - upload_start) * 1000, 2)

        # Execute Zero-Trust Security Pipeline
        pipeline_result: SecurityPipelineResult = SecurityPipeline.execute(
            file_bytes=file_bytes,
            original_filename=original_filename,
            declared_mime=declared_mime,
            document_category=document_category,
            upload_time_ms=upload_time_ms
        )

        # Create Database Upload record
        upload_record = Upload(
            user_id=user_id,
            original_filename=original_filename,
            stored_filename=pipeline_result.stored_filename,
            extension=pipeline_result.extension,
            declared_mime=pipeline_result.declared_mime,
            detected_mime=pipeline_result.detected_mime,
            size_bytes=pipeline_result.size_bytes,
            sha256=pipeline_result.sha256,
            magic_signature=pipeline_result.magic_signature,
            document_category=document_category,
            status=pipeline_result.status,
            decision=pipeline_result.decision,
            risk_score=pipeline_result.risk_score,
            severity=pipeline_result.severity,
            storage_zone=pipeline_result.storage_zone,
            is_sanitized=pipeline_result.is_sanitized,
            sanitization_details=pipeline_result.sanitization_details,
            upload_duration_ms=pipeline_result.upload_duration_ms,
            analysis_duration_ms=pipeline_result.analysis_duration_ms,
            scan_duration_ms=pipeline_result.scan_duration_ms,
            total_duration_ms=pipeline_result.total_duration_ms
        )
        db.add(upload_record)
        db.flush()

        # Persist Security Findings
        for finding in pipeline_result.findings:
            f_record = SecurityFinding(
                upload_id=upload_record.id,
                rule_id=finding["rule_id"],
                category=finding["category"],
                severity=finding["severity"],
                title=finding["title"],
                description=finding["description"],
                evidence=finding["evidence"],
                score_contribution=finding["score_contribution"]
            )
            db.add(f_record)

        # Persist Scan Result
        scan_rec = ScanResult(
            upload_id=upload_record.id,
            scanner_name=pipeline_result.scanner_result.scanner_name,
            scanner_status=pipeline_result.scanner_result.status,
            scanner_result=pipeline_result.scanner_result.details,
            scan_duration_ms=pipeline_result.scanner_result.duration_ms
        )
        db.add(scan_rec)

        # Log Final Audit Event
        audit_final = AuditLog(
            user_id=user_id,
            upload_id=upload_record.id,
            action=f"DECISION_{pipeline_result.decision}",
            actor=actor_name,
            ip_address=ip_address,
            details=f"File '{original_filename}' evaluated. Risk Score: {pipeline_result.risk_score}/100 ({pipeline_result.severity}). Decision: {pipeline_result.decision}. Storage Zone: {pipeline_result.storage_zone.upper()}."
        )
        db.add(audit_final)
        
        db.commit()
        db.refresh(upload_record)
        return upload_record

