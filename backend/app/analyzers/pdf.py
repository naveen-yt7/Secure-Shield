import io
import re
from typing import Dict, Any, List, Tuple
from pypdf import PdfReader

class PDFStructuralAnalyzer:
    """
    Safely inspects PDF document structure, metadata, and scans for active content:
    - /JavaScript, /JS
    - /OpenAction, /AA
    - /Launch
    - /EmbeddedFiles, /RichMedia
    """

    SUSPICIOUS_TOKENS = [
        (b"/JavaScript", "RULE_PDF_ACTIVE_CONTENT_JS", "Active /JavaScript dictionary detected in PDF objects."),
        (b"/JS", "RULE_PDF_ACTIVE_CONTENT_JS", "Active /JS execution script stream detected in PDF objects."),
        (b"/OpenAction", "RULE_PDF_OPENACTION", "Automated /OpenAction trigger found in document catalog."),
        (b"/AA", "RULE_PDF_OPENACTION", "Additional Actions (/AA) automatic trigger detected."),
        (b"/Launch", "RULE_PDF_LAUNCH_ACTION", "Dangerous /Launch process execution dictionary found in PDF."),
        (b"/EmbeddedFiles", "RULE_PDF_EMBEDDED_FILES", "/EmbeddedFiles container with attached binaries detected."),
        (b"/RichMedia", "RULE_PDF_EMBEDDED_FILES", "/RichMedia executable component container detected.")
    ]

    @classmethod
    def analyze(cls, file_bytes: bytes) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        findings: List[Dict[str, Any]] = []
        metadata: Dict[str, Any] = {
            "page_count": 0,
            "pdf_version": "UNKNOWN",
            "is_encrypted": False,
            "title": None,
            "author": None,
            "creator": None,
            "producer": None
        }

        # 1. Byte-level stream inspection for active content indicators
        for token, rule_id, desc in cls.SUSPICIOUS_TOKENS:
            if token in file_bytes:
                # Extract surrounding context for evidence
                idx = file_bytes.find(token)
                snippet = file_bytes[max(0, idx - 20):min(len(file_bytes), idx + 50)]
                # Safe ASCII representation
                safe_evidence = "".join([chr(b) if 32 <= b <= 126 else "." for b in snippet])
                findings.append({
                    "rule_id": rule_id,
                    "evidence": f"Found token {token.decode('latin1', errors='ignore')} in PDF stream. Context: '{safe_evidence}'",
                    "custom_description": desc
                })

        # 2. Structural parsing with PyPDF
        try:
            pdf_buf = io.BytesIO(file_bytes)
            reader = PdfReader(pdf_buf, strict=False)
            
            metadata["page_count"] = len(reader.pages)
            metadata["is_encrypted"] = reader.is_encrypted
            
            if reader.pdf_header:
                metadata["pdf_version"] = reader.pdf_header
                
            doc_info = reader.metadata
            if doc_info:
                metadata["title"] = doc_info.title
                metadata["author"] = doc_info.author
                metadata["creator"] = doc_info.creator
                metadata["producer"] = doc_info.producer

            # Check root catalog dictionary for active actions
            try:
                trailer = getattr(reader, "trailer", {}) or {}
                root = trailer.get("/Root", {}) if hasattr(trailer, "get") else {}
                if hasattr(root, "get_object"):
                    root = root.get_object()
                
                if "/OpenAction" in root and not any(f["rule_id"] == "RULE_PDF_OPENACTION" for f in findings):
                    findings.append({
                        "rule_id": "RULE_PDF_OPENACTION",
                        "evidence": "Document /Root catalog contains active /OpenAction entry."
                    })
                if "/Names" in root:
                    names = root["/Names"]
                    if hasattr(names, "get_object"):
                        names = names.get_object()
                    if "/JavaScript" in names and not any(f["rule_id"] == "RULE_PDF_ACTIVE_CONTENT_JS" for f in findings):
                        findings.append({
                            "rule_id": "RULE_PDF_ACTIVE_CONTENT_JS",
                            "evidence": "Document /Names dictionary contains registered /JavaScript entries."
                        })
                    if "/EmbeddedFiles" in names and not any(f["rule_id"] == "RULE_PDF_EMBEDDED_FILES" for f in findings):
                        findings.append({
                            "rule_id": "RULE_PDF_EMBEDDED_FILES",
                            "evidence": "Document /Names dictionary contains registered /EmbeddedFiles."
                        })
            except Exception:
                pass

        except Exception as e:
            findings.append({
                "rule_id": "RULE_PDF_MALFORMED",
                "evidence": f"PDF parser failed to parse document structure: {type(e).__name__}: {str(e)}"
            })

        return metadata, findings
