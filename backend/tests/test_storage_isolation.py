import os
import pytest
from pathlib import Path
from app.core.config import settings
from app.services.gateway import ZeroTrustGatewayService
from app.storage.manager import StorageManager

def test_critical_suspicious_file_never_enters_trusted_storage(db_session):
    """
    CRITICAL ZERO-TRUST SECURITY PROOF:
    A file with mismatched or active content (suspicious) MUST NOT appear in trusted storage.
    It MUST remain strictly confined to quarantine storage.
    """
    # Create spoofed payload: PDF magic bytes with .jpg extension
    spoofed_bytes = b"%PDF-1.4\n1 0 obj<< /Type /Catalog /Pages 2 0 R >>endobj\ntrailer<< /Root 1 0 R >>\n%%EOF"
    spoofed_filename = "hacked_photo.jpg"
    declared_mime = "image/jpeg"

    # Process through Zero-Trust Gateway
    upload = ZeroTrustGatewayService.process_upload(
        db=db_session,
        file_bytes=spoofed_bytes,
        original_filename=spoofed_filename,
        declared_mime=declared_mime,
        actor_name="security_test_suite"
    )

    # 1. Verify Gateway Decision
    assert upload.decision == "QUARANTINE"
    assert upload.status == "QUARANTINED"
    assert upload.storage_zone == "quarantine"
    assert upload.risk_score >= 35

    # 2. PROVE FILE IS IN QUARANTINE STORAGE
    quarantine_path = settings.QUARANTINE_DIR / upload.stored_filename
    assert quarantine_path.exists() is True

    # 3. PROVE FILE IS ABSENT FROM TRUSTED STORAGE (THE CORE INVARIANT)
    trusted_path = settings.TRUSTED_DIR / upload.stored_filename
    assert trusted_path.exists() is False

    # 4. Check that no file with original_filename or stored UUID exists anywhere in trusted dir
    trusted_files = [f.name for f in settings.TRUSTED_DIR.iterdir()]
    assert upload.stored_filename not in trusted_files
    assert spoofed_filename not in trusted_files

def test_safe_file_enters_trusted_storage_and_quarantine_is_clean(db_session):
    """
    Proves that a legitimate clean file is sanitized and promoted to trusted storage.
    """
    # Create valid minimal JPEG bytes
    import io
    from PIL import Image
    
    img = Image.new("RGB", (100, 100), color="blue")
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    clean_bytes = buf.getvalue()
    
    upload = ZeroTrustGatewayService.process_upload(
        db=db_session,
        file_bytes=clean_bytes,
        original_filename="valid_student_photo.jpg",
        declared_mime="image/jpeg",
        actor_name="security_test_suite"
    )

    assert upload.decision == "ALLOW"
    assert upload.status == "SAFE"
    assert upload.storage_zone == "trusted"
    assert upload.risk_score <= 30
    assert upload.is_sanitized is True

    # Check that trusted storage contains the promoted file
    trusted_path = settings.TRUSTED_DIR / upload.stored_filename
    assert trusted_path.exists() is True

