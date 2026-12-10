import pytest
from app.risk.engine import RiskEngine

def test_clean_findings_produces_low_risk_allow():
    res = RiskEngine.evaluate([])
    assert res.risk_score == 0
    assert res.severity == "LOW"
    assert res.decision == "ALLOW"
    assert res.status == "SAFE"

def test_identity_mismatch_produces_high_risk_quarantine():
    res = RiskEngine.evaluate([
        {"rule_id": "RULE_IDENTITY_MISMATCH", "evidence": "Spoofed format"}
    ])
    assert res.risk_score == 35
    assert res.severity == "MEDIUM" or res.severity == "HIGH"
    assert res.decision == "QUARANTINE"

def test_active_content_produces_critical_block():
    res = RiskEngine.evaluate([
        {"rule_id": "RULE_PDF_ACTIVE_CONTENT_JS", "evidence": "app.alert()"},
        {"rule_id": "RULE_PDF_OPENACTION", "evidence": "Auto-trigger"}
    ])
    # 45 + 25 = 70 score, severity CRITICAL due to active JS
    assert res.risk_score == 70
    assert res.severity == "CRITICAL"
    assert res.decision == "BLOCK"

def test_score_capping_and_deduplication():
    # Multiple duplicates of the same rule
    res = RiskEngine.evaluate([
        {"rule_id": "RULE_MALWARE_DETECTED", "evidence": "Threat 1"},
        {"rule_id": "RULE_MALWARE_DETECTED", "evidence": "Threat 1 duplicated"},
        {"rule_id": "RULE_DOCX_MACRO_PRESENT", "evidence": "VBA"},
        {"rule_id": "RULE_PDF_LAUNCH_ACTION", "evidence": "Launch"}
    ])
    # Score must be capped at 100
    assert res.risk_score == 100
    assert len(res.findings) == 3 # Deduplicated
    assert res.severity == "CRITICAL"
    assert res.decision == "BLOCK"

