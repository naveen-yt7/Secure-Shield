import io
import zipfile
import xml.etree.ElementTree as ET
from typing import Dict, Any, List, Tuple

class DOCXStructuralAnalyzer:
    """
    Safely inspects Microsoft Word (DOCX / OpenXML) package structure without execution:
    - Scans for embedded VBA macros (word/vbaProject.bin)
    - Detects embedded OLE binaries (word/embeddings/)
    - Inspects external relationship targets
    - Validates ZIP container integrity
    """

    @classmethod
    def analyze(cls, file_bytes: bytes) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        findings: List[Dict[str, Any]] = []
        metadata: Dict[str, Any] = {
            "has_macros": False,
            "has_ole_objects": False,
            "entry_count": 0,
            "external_links_count": 0,
            "content_types": []
        }

        try:
            zip_buf = io.BytesIO(file_bytes)
            with zipfile.ZipFile(zip_buf, 'r') as z:
                namelist = z.namelist()
                metadata["entry_count"] = len(namelist)

                # 1. Check for VBA Macros
                macro_files = [n for n in namelist if "vbaProject.bin" in n or "vbaData.xml" in n]
                if macro_files:
                    metadata["has_macros"] = True
                    findings.append({
                        "rule_id": "RULE_DOCX_MACRO_PRESENT",
                        "evidence": f"VBA Macro binary parts detected in OpenXML archive: {', '.join(macro_files)}"
                    })

                # 2. Check for Embedded OLE objects
                ole_files = [n for n in namelist if "embeddings/oleObject" in n or "embeddings/package" in n]
                if ole_files:
                    metadata["has_ole_objects"] = True
                    findings.append({
                        "rule_id": "RULE_DOCX_OLE_OBJECT",
                        "evidence": f"Embedded OLE binary objects detected: {', '.join(ole_files)}"
                    })

                # 3. Inspect Relationships for external targets
                for name in namelist:
                    if name.endswith(".rels"):
                        try:
                            xml_content = z.read(name)
                            root = ET.fromstring(xml_content)
                            for elem in root.iter():
                                target_mode = elem.attrib.get("TargetMode")
                                target = elem.attrib.get("Target", "")
                                if target_mode == "External":
                                    metadata["external_links_count"] += 1
                                    # Check for suspicious external schemas or script targets
                                    if any(s in target.lower() for s in ["javascript:", "cmd:", "ms-msdt:", "powershell:"]):
                                        findings.append({
                                            "rule_id": "RULE_DOCX_SUSPICIOUS_RELATION",
                                            "evidence": f"Suspicious external relationship protocol detected: '{target}' in {name}"
                                        })
                        except Exception:
                            pass

                # 4. Inspect [Content_Types].xml
                if "[Content_Types].xml" in namelist:
                    try:
                        ct_content = z.read("[Content_Types].xml")
                        if b"macroEnabled" in ct_content and not metadata["has_macros"]:
                            metadata["has_macros"] = True
                            findings.append({
                                "rule_id": "RULE_DOCX_MACRO_PRESENT",
                                "evidence": "Content_Types specifies macroEnabled document template."
                            })
                    except Exception:
                        pass

        except Exception as e:
            findings.append({
                "rule_id": "RULE_DOCX_MALFORMED",
                "evidence": f"DOCX container is not a valid OpenXML ZIP archive: {type(e).__name__}: {str(e)}"
            })

        return metadata, findings
