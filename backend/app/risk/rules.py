from dataclasses import dataclass
from typing import Dict, Optional

@dataclass
class RuleDefinition:
    rule_id: str
    category: str  # "IDENTITY", "STRUCTURE", "ACTIVE_CONTENT", "MALWARE", "CONTAINER", "METADATA"
    severity: str  # "LOW", "MEDIUM", "HIGH", "CRITICAL"
    score_contribution: int
    title: str
    description: str

# Deterministic Security Rule Registry
SECURITY_RULES: Dict[str, RuleDefinition] = {
    "RULE_IDENTITY_MISMATCH": RuleDefinition(
        rule_id="RULE_IDENTITY_MISMATCH",
        category="IDENTITY",
        severity="HIGH",
        score_contribution=35,
        title="File Format Identity Mismatch",
        description="The declared filename extension or client MIME type does not match the actual detected file signature (magic bytes)."
    ),
    "RULE_EXTENSION_UNSUPPORTED": RuleDefinition(
        rule_id="RULE_EXTENSION_UNSUPPORTED",
        category="IDENTITY",
        severity="HIGH",
        score_contribution=40,
        title="Disallowed File Extension",
        description="The upload attempted to use an unapproved file extension outside the Zero-Trust allowlist."
    ),
    "RULE_MIME_UNSUPPORTED": RuleDefinition(
        rule_id="RULE_MIME_UNSUPPORTED",
        category="IDENTITY",
        severity="MEDIUM",
        score_contribution=25,
        title="Unapproved MIME Type",
        description="The detected MIME type is not among the allowed document formats."
    ),
    "RULE_NULL_BYTES_DETECTED": RuleDefinition(
        rule_id="RULE_NULL_BYTES_DETECTED",
        category="IDENTITY",
        severity="HIGH",
        score_contribution=35,
        title="Null-Byte Injection Indicator",
        description="The uploaded filename or header contains null byte sequences commonly used for path and parser bypass."
    ),
    "RULE_DOUBLE_EXTENSION": RuleDefinition(
        rule_id="RULE_DOUBLE_EXTENSION",
        category="IDENTITY",
        severity="MEDIUM",
        score_contribution=20,
        title="Suspicious Double Extension Pattern",
        description="The filename contains multiple sequential extensions (e.g. document.pdf.exe) mimicking legitimate documents."
    ),
    "RULE_IMAGE_MALFORMED": RuleDefinition(
        rule_id="RULE_IMAGE_MALFORMED",
        category="STRUCTURE",
        severity="HIGH",
        score_contribution=35,
        title="Malformed Image Bitstream",
        description="The image parser failed while decoding bitstream chunks or encountered truncated image data."
    ),
    "RULE_IMAGE_DIMENSION_ANOMALY": RuleDefinition(
        rule_id="RULE_IMAGE_DIMENSION_ANOMALY",
        category="STRUCTURE",
        severity="MEDIUM",
        score_contribution=20,
        title="Image Dimension Anomaly",
        description="Image dimensions exceed maximum practical resolution limits or contain anomalous zero-dimension headers."
    ),
    "RULE_PDF_MALFORMED": RuleDefinition(
        rule_id="RULE_PDF_MALFORMED",
        category="STRUCTURE",
        severity="HIGH",
        score_contribution=35,
        title="Corrupted or Malformed PDF Structure",
        description="PDF document syntax is broken, xref table is corrupt, or critical dictionary objects failed parsing."
    ),
    "RULE_PDF_ACTIVE_CONTENT_JS": RuleDefinition(
        rule_id="RULE_PDF_ACTIVE_CONTENT_JS",
        category="ACTIVE_CONTENT",
        severity="CRITICAL",
        score_contribution=45,
        title="PDF Embedded JavaScript Detected",
        description="The PDF contains /JavaScript or /JS active execution dictionaries which violate Zero-Trust document guidelines."
    ),
    "RULE_PDF_OPENACTION": RuleDefinition(
        rule_id="RULE_PDF_OPENACTION",
        category="ACTIVE_CONTENT",
        severity="MEDIUM",
        score_contribution=25,
        title="Automated Trigger Action (/OpenAction)",
        description="The PDF specifies an /OpenAction dictionary that triggers automated client-side execution upon opening."
    ),
    "RULE_PDF_LAUNCH_ACTION": RuleDefinition(
        rule_id="RULE_PDF_LAUNCH_ACTION",
        category="ACTIVE_CONTENT",
        severity="CRITICAL",
        score_contribution=50,
        title="PDF External Process Launch Action (/Launch)",
        description="The PDF contains a /Launch action designed to execute external applications or commands on client viewers."
    ),
    "RULE_PDF_EMBEDDED_FILES": RuleDefinition(
        rule_id="RULE_PDF_EMBEDDED_FILES",
        category="CONTAINER",
        severity="HIGH",
        score_contribution=30,
        title="Embedded Binary Files in PDF (/EmbeddedFiles)",
        description="The PDF packages arbitrary embedded binary streams or attachments inside its object tree."
    ),
    "RULE_DOCX_MALFORMED": RuleDefinition(
        rule_id="RULE_DOCX_MALFORMED",
        category="STRUCTURE",
        severity="HIGH",
        score_contribution=35,
        title="Malformed DOCX ZIP Container",
        description="The DOCX container is not a valid OpenXML archive or has invalid XML relationships."
    ),
    "RULE_DOCX_MACRO_PRESENT": RuleDefinition(
        rule_id="RULE_DOCX_MACRO_PRESENT",
        category="ACTIVE_CONTENT",
        severity="CRITICAL",
        score_contribution=50,
        title="VBA Macro Binary Detected (vbaProject.bin)",
        description="The document contains macro code storage parts (vbaProject.bin) which enable programmatic execution."
    ),
    "RULE_DOCX_OLE_OBJECT": RuleDefinition(
        rule_id="RULE_DOCX_OLE_OBJECT",
        category="CONTAINER",
        severity="HIGH",
        score_contribution=35,
        title="Embedded OLE Object / Binary Package",
        description="The document packages embedded OLE objects or binary controls capable of external interaction."
    ),
    "RULE_DOCX_SUSPICIOUS_RELATION": RuleDefinition(
        rule_id="RULE_DOCX_SUSPICIOUS_RELATION",
        category="STRUCTURE",
        severity="MEDIUM",
        score_contribution=25,
        title="External Relationship Reference",
        description="The document references remote external targets or suspicious protocol handlers."
    ),
    "RULE_MALWARE_DETECTED": RuleDefinition(
        rule_id="RULE_MALWARE_DETECTED",
        category="MALWARE",
        severity="CRITICAL",
        score_contribution=60,
        title="Antivirus Threat Signature Detected",
        description="Antivirus engine matched a known malware signature or suspicious heuristic."
    ),
}
