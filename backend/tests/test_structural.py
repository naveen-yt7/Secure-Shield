import io
import zipfile
import pytest
from PIL import Image

from app.analyzers.image import ImageStructuralAnalyzer
from app.analyzers.pdf import PDFStructuralAnalyzer
from app.analyzers.docx import DOCXStructuralAnalyzer

def test_corrupted_image_detection():
    corrupt_bytes = b"\xFF\xD8\xFF\xE0\x00\x10JFIF\x00\x01CORRUPTED_TRUNCATED"
    meta, findings = ImageStructuralAnalyzer.analyze(corrupt_bytes, ".jpg")
    assert any(f["rule_id"] == "RULE_IMAGE_MALFORMED" for f in findings)

def test_pdf_javascript_active_content_detection():
    pdf_with_js = (
        b"%PDF-1.4\n"
        b"1 0 obj << /Type /Catalog /Pages 2 0 R /OpenAction 3 0 R >> endobj\n"
        b"2 0 obj << /Type /Pages /Kids [] /Count 0 >> endobj\n"
        b"3 0 obj << /Type /Action /S /JavaScript /JS (app.alert('X');) >> endobj\n"
        b"xref\n0 4\n0000000000 65535 f \n"
        b"trailer << /Size 4 /Root 1 0 R >>\nstartxref\n180\n%%EOF"
    )
    meta, findings = PDFStructuralAnalyzer.analyze(pdf_with_js)
    assert any(f["rule_id"] == "RULE_PDF_ACTIVE_CONTENT_JS" for f in findings)
    assert any(f["rule_id"] == "RULE_PDF_OPENACTION" for f in findings)

def test_docx_macro_detection():
    # Build in-memory zip representing docx with vbaProject.bin
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("[Content_Types].xml", b"<Types><Default Extension='xml' ContentType='application/xml'/></Types>")
        z.writestr("word/document.xml", b"<w:document><w:body><w:p/></w:body></w:document>")
        z.writestr("word/vbaProject.bin", b"VBA_BINARY_CODE_PAYLOAD")
    
    meta, findings = DOCXStructuralAnalyzer.analyze(buf.getvalue())
    assert meta["has_macros"] is True
    assert any(f["rule_id"] == "RULE_DOCX_MACRO_PRESENT" for f in findings)

