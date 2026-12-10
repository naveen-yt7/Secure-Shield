import os
import io
import struct
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw
from app.core.config import settings

class TestFixtureGenerator:
    """
    Generates deterministic, harmless test fixtures for hackathon demonstrations.
    NO real malware, NO real exploit payloads.
    All test files are purely benign structural fixtures designed to test Zero-Trust rules.
    """

    @classmethod
    def generate_all(cls) -> dict:
        """
        Generates all 7 test fixtures and saves them to backend/fixtures directory.
        Returns a dictionary with metadata, paths, and expected outcomes.
        """
        fixtures_dir = settings.FIXTURES_DIR
        os.makedirs(fixtures_dir, exist_ok=True)
        
        fixtures = {}

        # ----------------------------------------------------
        # TEST 1: Normal JPG (Valid Student Photograph)
        # ----------------------------------------------------
        jpg_path = fixtures_dir / "test1_normal_photo.jpg"
        img = Image.new("RGB", (400, 500), color=(28, 78, 128))
        draw = ImageDraw.Draw(img)
        draw.rectangle([50, 50, 350, 450], outline=(255, 255, 255), width=3)
        draw.text((100, 240), "STUDENT PHOTO", fill=(255, 255, 255))
        img.save(str(jpg_path), format="JPEG", quality=95)
        
        fixtures["TEST_1"] = {
            "name": "test1_normal_photo.jpg",
            "path": str(jpg_path),
            "label": "Test 1: Normal Candidate Photograph",
            "type": "image/jpeg",
            "category": "photograph",
            "description": "Legitimate student photograph with valid JPEG header and standard pixel dimensions.",
            "expected_decision": "ALLOW",
            "expected_status": "SAFE",
            "expected_risk": "LOW (0-30)",
            "expected_storage": "TRUSTED STORAGE (Sanitized)"
        }

        # ----------------------------------------------------
        # TEST 2: Normal PDF (Valid Educational Certificate)
        # ----------------------------------------------------
        pdf_path = fixtures_dir / "test2_normal_certificate.pdf"
        # Standard minimal PDF syntax
        pdf_content = (
            b"%PDF-1.4\n"
            b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n"
            b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n"
            b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R >> endobj\n"
            b"4 0 obj << /Length 55 >> stream\n"
            b"BT /F1 24 Tf 100 700 Td (UNIVERSITY DEGREE CERTIFICATE) Tj ET\n"
            b"endstream\n"
            b"endobj\n"
            b"xref\n0 5\n"
            b"0000000000 65535 f \n"
            b"0000000010 00000 n \n"
            b"0000000069 00000 n \n"
            b"0000000128 00000 n \n"
            b"0000000223 00000 n \n"
            b"trailer << /Size 5 /Root 1 0 R >>\n"
            b"startxref\n328\n%%EOF\n"
        )
        with open(pdf_path, "wb") as f:
            f.write(pdf_content)

        fixtures["TEST_2"] = {
            "name": "test2_normal_certificate.pdf",
            "path": str(pdf_path),
            "label": "Test 2: Normal Educational Certificate",
            "type": "application/pdf",
            "category": "certificate",
            "description": "Legitimate document certificate with standard PDF structure and zero active content.",
            "expected_decision": "ALLOW",
            "expected_status": "SAFE",
            "expected_risk": "LOW (0-30)",
            "expected_storage": "TRUSTED STORAGE"
        }

        # ----------------------------------------------------
        # TEST 3: Extension / Magic-Byte Mismatch Fixture
        # (PDF binary disguised with .jpg extension)
        # ----------------------------------------------------
        mismatch_path = fixtures_dir / "test3_spoofed_certificate.jpg"
        with open(mismatch_path, "wb") as f:
            # Writes PDF bytes into a file named .jpg
            f.write(pdf_content)

        fixtures["TEST_3"] = {
            "name": "test3_spoofed_certificate.jpg",
            "path": str(mismatch_path),
            "label": "Test 3: File Type Mismatch (PDF disguised as JPG)",
            "type": "image/jpeg",
            "category": "photograph",
            "description": "File has .jpg extension and declares image/jpeg MIME, but contains binary PDF magic bytes (%PDF-).",
            "expected_decision": "QUARANTINE",
            "expected_status": "QUARANTINED",
            "expected_risk": "HIGH (61-80)",
            "expected_storage": "QUARANTINE STORAGE ONLY"
        }

        # ----------------------------------------------------
        # TEST 4: Suspicious Active-Content PDF (Harmless /JavaScript and /OpenAction)
        # ----------------------------------------------------
        active_pdf_path = fixtures_dir / "test4_suspicious_active_content.pdf"
        active_pdf_content = (
            b"%PDF-1.4\n"
            b"1 0 obj << /Type /Catalog /Pages 2 0 R /OpenAction 5 0 R /Names << /JavaScript 6 0 R >> >> endobj\n"
            b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n"
            b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R >> endobj\n"
            b"4 0 obj << /Length 45 >> stream\n"
            b"BT /F1 20 Tf 100 700 Td (SUSPICIOUS DOCUMENT DEMO) Tj ET\n"
            b"endstream\n"
            b"endobj\n"
            b"5 0 obj << /Type /Action /S /JavaScript /JS (app.alert('Harmless Demo Notice');) >> endobj\n"
            b"6 0 obj << /Names [(DocOpen) 5 0 R] >> endobj\n"
            b"xref\n0 7\n"
            b"0000000000 65535 f \n"
            b"0000000010 00000 n \n"
            b"0000000115 00000 n \n"
            b"0000000174 00000 n \n"
            b"0000000269 00000 n \n"
            b"0000000364 00000 n \n"
            b"0000000454 00000 n \n"
            b"trailer << /Size 7 /Root 1 0 R >>\n"
            b"startxref\n505\n%%EOF\n"
        )
        with open(active_pdf_path, "wb") as f:
            f.write(active_pdf_content)

        fixtures["TEST_4"] = {
            "name": "test4_suspicious_active_content.pdf",
            "path": str(active_pdf_path),
            "label": "Test 4: Suspicious Active-Content PDF (/JavaScript + /OpenAction)",
            "type": "application/pdf",
            "category": "certificate",
            "description": "Benign PDF containing active execution dictionaries (/JavaScript and /OpenAction). Triggers active-content rules.",
            "expected_decision": "BLOCK / QUARANTINE",
            "expected_status": "BLOCKED",
            "expected_risk": "CRITICAL (81-100)",
            "expected_storage": "QUARANTINE STORAGE ONLY"
        }

        # ----------------------------------------------------
        # TEST 5: Oversized File (Exceeds size boundary)
        # ----------------------------------------------------
        oversized_path = fixtures_dir / "test5_oversized_payload.bin"
        # Create 11 MB dummy file (exceeds 10MB limit)
        with open(oversized_path, "wb") as f:
            f.write(b"0" * (11 * 1024 * 1024))

        fixtures["TEST_5"] = {
            "name": "test5_oversized_payload.bin",
            "path": str(oversized_path),
            "label": "Test 5: Oversized Upload (11 MB)",
            "type": "application/octet-stream",
            "category": "general",
            "description": "File exceeding the 10 MB maximum request payload limit to verify perimeter rate and size controls.",
            "expected_decision": "REJECT",
            "expected_status": "REJECTED",
            "expected_risk": "HIGH",
            "expected_storage": "REJECTED AT PERIMETER"
        }

        # ----------------------------------------------------
        # TEST 6: Unsupported Executable Format (.exe payload)
        # ----------------------------------------------------
        unsupported_path = fixtures_dir / "test6_unsupported_binary.exe"
        # Benign binary stub with MZ header
        exe_stub = b"MZ\x90\x00\x03\x00\x00\x00\x04\x00\x00\x00\xff\xff\x00\x00" + b"This is a harmless PE executable test fixture for Zero-Trust validation.\x00" * 10
        with open(unsupported_path, "wb") as f:
            f.write(exe_stub)

        fixtures["TEST_6"] = {
            "name": "test6_unsupported_binary.exe",
            "path": str(unsupported_path),
            "label": "Test 6: Disallowed Executable Format (.exe)",
            "type": "application/x-dosexec",
            "category": "general",
            "description": "Windows PE binary with MZ header attempting to bypass document gateway.",
            "expected_decision": "REJECT / QUARANTINE",
            "expected_status": "BLOCKED",
            "expected_risk": "CRITICAL (81-100)",
            "expected_storage": "QUARANTINE / REJECTED"
        }

        # ----------------------------------------------------
        # TEST 7: Malformed Image File (Corrupted bitstream)
        # ----------------------------------------------------
        malformed_path = fixtures_dir / "test7_corrupted_image.png"
        # PNG signature followed by truncated corrupt garbage
        malformed_png = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x01\x00\x00\x00\x01\x00\x08\x06\x00\x00\x00CORRUPTED_BITSTREAM_GARBAGE_PAYLOAD"
        with open(malformed_path, "wb") as f:
            f.write(malformed_png)

        fixtures["TEST_7"] = {
            "name": "test7_corrupted_image.png",
            "path": str(malformed_path),
            "label": "Test 7: Malformed Corrupted PNG Bitstream",
            "type": "image/png",
            "category": "signature",
            "description": "Image with valid PNG magic header followed by malformed/truncated chunk data that fails structural decompression.",
            "expected_decision": "QUARANTINE",
            "expected_status": "QUARANTINED",
            "expected_risk": "HIGH (61-80)",
            "expected_storage": "QUARANTINE STORAGE ONLY"
        }

        return fixtures

