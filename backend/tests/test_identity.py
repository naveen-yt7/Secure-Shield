import pytest
from app.analyzers.identity import IdentityValidator

def test_valid_jpeg_identity():
    jpeg_header = b"\xFF\xD8\xFF\xE0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00"
    summary, findings = IdentityValidator.validate("photo.jpg", "image/jpeg", jpeg_header)
    assert summary["detected_format"] == "JPEG"
    assert summary["detected_mime"] == "image/jpeg"
    assert len(findings) == 0

def test_mismatched_extension_detected():
    # PDF disguised as PNG
    pdf_bytes = b"%PDF-1.5\nsome text stream\n%%EOF"
    summary, findings = IdentityValidator.validate("certificate.png", "image/png", pdf_bytes)
    assert summary["detected_format"] == "PDF"
    assert any(f["rule_id"] == "RULE_IDENTITY_MISMATCH" for f in findings)

def test_executable_pe_detected():
    exe_bytes = b"MZ\x90\x00\x03\x00\x00\x00"
    summary, findings = IdentityValidator.validate("document.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", exe_bytes)
    assert summary["detected_format"] == "EXECUTABLE_PE"
    assert any(f["rule_id"] == "RULE_IDENTITY_MISMATCH" for f in findings)

def test_null_byte_injection_detected():
    jpeg_header = b"\xFF\xD8\xFF\xE0\x00\x10JFIF"
    summary, findings = IdentityValidator.validate("photo.jpg\x00.exe", "image/jpeg", jpeg_header)
    assert any(f["rule_id"] == "RULE_NULL_BYTES_DETECTED" for f in findings)

def test_double_extension_detected():
    jpeg_header = b"\xFF\xD8\xFF\xE0"
    summary, findings = IdentityValidator.validate("identity_card.pdf.jpg", "image/jpeg", jpeg_header)
    assert any(f["rule_id"] == "RULE_DOUBLE_EXTENSION" for f in findings)

