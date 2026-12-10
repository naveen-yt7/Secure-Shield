import os
import re
from typing import Dict, Any, List, Tuple
from app.core.config import settings

class IdentityValidator:
    """
    Validates file identity independently across:
    1. Declared filename and extension
    2. Declared client MIME type
    3. Actual binary magic bytes / signature
    4. Detected MIME type
    """

    MAGIC_SIGNATURES = {
        "JPEG": (b"\xFF\xD8\xFF", "image/jpeg", [".jpg", ".jpeg"]),
        "PNG": (b"\x89PNG\r\n\x1a\n", "image/png", [".png"]),
        "PDF": (b"%PDF-", "application/pdf", [".pdf"]),
        "ZIP_DOCX": (b"PK\x03\x04", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", [".docx"]),
        "EXECUTABLE_PE": (b"MZ", "application/x-dosexec", [".exe", ".dll", ".bat"]),
        "EXECUTABLE_ELF": (b"\x7fELF", "application/x-executable", [".elf", ".so", ".bin"]),
        "SCRIPT_SHEBANG": (b"#!", "text/x-shellscript", [".sh", ".bash", ".py"])
    }

    @classmethod
    def detect_magic(cls, file_bytes: bytes) -> Tuple[str, str, str]:
        """
        Determines the format, detected MIME, and human readable signature.
        Returns (detected_format_key, detected_mime, magic_hex_str).
        """
        if not file_bytes:
            return "EMPTY", "application/x-empty", "00"
            
        header = file_bytes[:16]
        hex_sig = header[:8].hex().upper()
        
        # Check standard signatures
        if header.startswith(b"\xFF\xD8\xFF"):
            return "JPEG", "image/jpeg", f"FF D8 FF ({hex_sig})"
        elif header.startswith(b"\x89PNG\r\n\x1a\n"):
            return "PNG", "image/png", f"89 50 4E 47 0D 0A 1A 0A ({hex_sig})"
        elif header.startswith(b"%PDF-"):
            return "PDF", "application/pdf", f"25 50 44 46 ({hex_sig})"
        elif header.startswith(b"PK\x03\x04"):
            # Check if DOCX or generic ZIP
            if b"word/" in file_bytes[:4096] or b"[Content_Types].xml" in file_bytes[:4096]:
                return "ZIP_DOCX", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", f"PK 03 04 ({hex_sig})"
            return "ZIP", "application/zip", f"PK 03 04 ({hex_sig})"
        elif header.startswith(b"MZ"):
            return "EXECUTABLE_PE", "application/x-dosexec", f"4D 5A ({hex_sig})"
        elif header.startswith(b"\x7fELF"):
            return "EXECUTABLE_ELF", "application/x-executable", f"7F 45 4C 46 ({hex_sig})"
        elif header.startswith(b"#!"):
            return "SCRIPT_SHEBANG", "text/x-shellscript", f"23 21 ({hex_sig})"
            
        return "UNKNOWN", "application/octet-stream", hex_sig

    @classmethod
    def validate(
        cls,
        original_filename: str,
        declared_mime: str,
        file_bytes: bytes
    ) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """
        Runs comprehensive identity cross-checks.
        Returns (identity_summary_dict, list_of_security_findings).
        """
        findings: List[Dict[str, Any]] = []
        
        # Extract extension
        ext = os.path.splitext(original_filename)[1].lower() if original_filename else ""
        
        # Detect actual binary magic bytes
        detected_key, detected_mime, magic_sig = cls.detect_magic(file_bytes)
        
        # Check 1: Null bytes in filename or header
        if "\x00" in original_filename:
            findings.append({
                "rule_id": "RULE_NULL_BYTES_DETECTED",
                "evidence": f"Filename contains null byte sequence: {repr(original_filename)}"
            })
            
        # Check 2: Double extension detection (e.g., sample.pdf.exe or doc.jpg.pdf)
        name_parts = original_filename.lower().split(".")
        if len(name_parts) > 2 and any(p in ["jpg", "jpeg", "png", "pdf", "docx", "exe", "sh", "bat", "js"] for p in name_parts[1:-1]):
            findings.append({
                "rule_id": "RULE_DOUBLE_EXTENSION",
                "evidence": f"Multiple file extensions detected in filename: '{original_filename}'"
            })
            
        # Check 3: Allowed Extension
        if ext not in settings.ALLOWED_EXTENSIONS:
            findings.append({
                "rule_id": "RULE_EXTENSION_UNSUPPORTED",
                "evidence": f"Extension '{ext}' is not in the Zero-Trust allowed extensions list: {settings.ALLOWED_EXTENSIONS}"
            })
            
        # Check 4: Format / Extension Mismatch Detection
        if detected_key in cls.MAGIC_SIGNATURES:
            sig_bytes, expected_mime, valid_exts = cls.MAGIC_SIGNATURES[detected_key]
            if ext not in valid_exts:
                findings.append({
                    "rule_id": "RULE_IDENTITY_MISMATCH",
                    "evidence": f"Extension '{ext}' does not match detected format '{detected_key}' (expected one of: {valid_exts}). Header: {magic_sig}"
                })
        elif detected_key in ["EXECUTABLE_PE", "EXECUTABLE_ELF", "SCRIPT_SHEBANG"]:
            findings.append({
                "rule_id": "RULE_IDENTITY_MISMATCH",
                "evidence": f"Dangerous executable binary signature '{detected_key}' detected disguised under extension '{ext}'."
            })
        elif detected_key == "UNKNOWN":
            findings.append({
                "rule_id": "RULE_IDENTITY_MISMATCH",
                "evidence": f"Unrecognized or spoofed binary signature for extension '{ext}'. Magic hex: {magic_sig}"
            })
            
        # Summary dict
        summary = {
            "original_filename": original_filename,
            "extension": ext,
            "declared_mime": declared_mime,
            "detected_mime": detected_mime,
            "magic_signature": magic_sig,
            "detected_format": detected_key,
            "size_bytes": len(file_bytes)
        }
        
        return summary, findings

