import time
from pathlib import Path
from typing import Dict, Any, List, Tuple, Optional

from app.core.config import settings
from app.analyzers.identity import IdentityValidator
from app.analyzers.image import ImageStructuralAnalyzer
from app.analyzers.pdf import PDFStructuralAnalyzer
from app.analyzers.docx import DOCXStructuralAnalyzer
from app.scanners import get_scanner, ScannerResult
from app.risk.engine import RiskEngine, RiskAssessmentResult
from app.sanitizers import SanitizerGateway
from app.storage.manager import StorageManager

class SecurityPipelineResult:
    def __init__(
        self,
        stored_filename: str,
        original_filename: str,
        extension: str,
        declared_mime: str,
        detected_mime: str,
        size_bytes: int,
        sha256: str,
        magic_signature: str,
        risk_score: int,
        severity: str,
        decision: str,
        status: str,
        storage_zone: str,
        is_sanitized: bool,
        sanitization_details: str,
        scanner_result: ScannerResult,
        findings: List[Dict[str, Any]],
        analysis_metadata: Dict[str, Any],
        upload_duration_ms: float,
        analysis_duration_ms: float,
        scan_duration_ms: float,
        total_duration_ms: float,
        recommendation: str
    ):
        self.stored_filename = stored_filename
        self.original_filename = original_filename
        self.extension = extension
        self.declared_mime = declared_mime
        self.detected_mime = detected_mime
        self.size_bytes = size_bytes
        self.sha256 = sha256
        self.magic_signature = magic_signature
        self.risk_score = risk_score
        self.severity = severity
        self.decision = decision
        self.status = status
        self.storage_zone = storage_zone
        self.is_sanitized = is_sanitized
        self.sanitization_details = sanitization_details
        self.scanner_result = scanner_result
        self.findings = findings
        self.analysis_metadata = analysis_metadata
        self.upload_duration_ms = upload_duration_ms
        self.analysis_duration_ms = analysis_duration_ms
        self.scan_duration_ms = scan_duration_ms
        self.total_duration_ms = total_duration_ms
        self.recommendation = recommendation

class SecurityPipeline:
    """
    Zero-Trust Security Analysis Pipeline.
    Orchestrates identity checks, format structural parsing, malware scanning,
    deterministic risk scoring, sanitization, and physical storage promotion.
    """

    @classmethod
    def execute(
        cls,
        file_bytes: bytes,
        original_filename: str,
        declared_mime: str,
        document_category: str = "general",
        upload_time_ms: float = 0.0
    ) -> SecurityPipelineResult:
        pipeline_start = time.perf_counter()
        
        # --- STAGE 1: QUARANTINE FIRST ---
        # File is immediately written to isolated quarantine under randomized UUID
        stored_filename, quarantine_path, sha256_hash, file_size = StorageManager.save_to_quarantine(
            file_bytes, original_filename
        )

        all_findings: List[Dict[str, Any]] = []
        analysis_metadata: Dict[str, Any] = {}

        # --- STAGE 2: IDENTITY VALIDATION ---
        analysis_start = time.perf_counter()
        identity_summary, identity_findings = IdentityValidator.validate(
            original_filename, declared_mime, file_bytes
        )
        all_findings.extend(identity_findings)
        analysis_metadata["identity"] = identity_summary
        ext = identity_summary["extension"]
        detected_format = identity_summary["detected_format"]

        # --- STAGE 3: FORMAT-AWARE STRUCTURAL ANALYSIS ---
        if ext in [".jpg", ".jpeg", ".png"] or detected_format in ["JPEG", "PNG"]:
            img_meta, img_findings = ImageStructuralAnalyzer.analyze(file_bytes, ext)
            analysis_metadata["image"] = img_meta
            all_findings.extend(img_findings)
            
        elif ext == ".pdf" or detected_format == "PDF":
            pdf_meta, pdf_findings = PDFStructuralAnalyzer.analyze(file_bytes)
            analysis_metadata["pdf"] = pdf_meta
            all_findings.extend(pdf_findings)
            
        elif ext == ".docx" or detected_format == "ZIP_DOCX":
            docx_meta, docx_findings = DOCXStructuralAnalyzer.analyze(file_bytes)
            analysis_metadata["docx"] = docx_meta
            all_findings.extend(docx_findings)

        analysis_duration = round((time.perf_counter() - analysis_start) * 1000, 2)

        # --- STAGE 4: MALWARE SCANNING ---
        scanner = get_scanner()
        scan_result = scanner.scan_file(quarantine_path)
        
        if scan_result.status == "INFECTED":
            all_findings.append({
                "rule_id": "RULE_MALWARE_DETECTED",
                "evidence": f"Scanner signature match: {scan_result.threat_name or scan_result.details}",
                "custom_description": f"Antivirus engine matched malware signature: {scan_result.threat_name}"
            })

        # --- STAGE 5: RISK ENGINE EVALUATION ---
        risk_assessment: RiskAssessmentResult = RiskEngine.evaluate(all_findings)

        # --- STAGE 6: DECISION & STORAGE ALLOCATION ---
        is_sanitized = False
        sanitization_details = "None"
        storage_zone = "quarantine"
        final_size = file_size
        final_sha256 = sha256_hash

        if risk_assessment.decision == "ALLOW":
            # Apply format sanitization if supported
            sanitized_ok, sanitized_bytes, sanit_msg = SanitizerGateway.sanitize(file_bytes, ext)
            is_sanitized = sanitized_ok
            sanitization_details = sanit_msg

            # Promote to Trusted Storage
            trusted_path, final_size, final_sha256 = StorageManager.promote_to_trusted(
                stored_filename,
                sanitized_bytes if sanitized_ok else None
            )
            storage_zone = "trusted"
        else:
            # Stays in Quarantine Storage
            storage_zone = "quarantine"

        total_duration = round((time.perf_counter() - pipeline_start) * 1000, 2)

        return SecurityPipelineResult(
            stored_filename=stored_filename,
            original_filename=original_filename,
            extension=ext,
            declared_mime=declared_mime,
            detected_mime=identity_summary["detected_mime"],
            size_bytes=final_size,
            sha256=final_sha256,
            magic_signature=identity_summary["magic_signature"],
            risk_score=risk_assessment.risk_score,
            severity=risk_assessment.severity,
            decision=risk_assessment.decision,
            status=risk_assessment.status,
            storage_zone=storage_zone,
            is_sanitized=is_sanitized,
            sanitization_details=sanitization_details,
            scanner_result=scan_result,
            findings=risk_assessment.findings,
            analysis_metadata=analysis_metadata,
            upload_duration_ms=upload_time_ms,
            analysis_duration_ms=analysis_duration,
            scan_duration_ms=scan_result.duration_ms,
            total_duration_ms=total_duration,
            recommendation=risk_assessment.recommendation
        )

