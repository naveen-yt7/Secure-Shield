from typing import List, Dict, Any, Tuple
from app.risk.rules import SECURITY_RULES, RuleDefinition
from app.core.config import settings

class RiskAssessmentResult:
    def __init__(
        self,
        risk_score: int,
        severity: str,
        decision: str,
        status: str,
        findings: List[Dict[str, Any]],
        recommendation: str
    ):
        self.risk_score = risk_score
        self.severity = severity
        self.decision = decision
        self.status = status
        self.findings = findings
        self.recommendation = recommendation

class RiskEngine:
    """
    Deterministic Zero-Trust Risk Scoring and Decision Engine.
    Transparent, explainable, and non-opaque.
    """

    @classmethod
    def evaluate(cls, raw_findings: List[Dict[str, Any]]) -> RiskAssessmentResult:
        """
        Evaluates a set of raw security findings and produces a structured risk report.
        raw_findings is a list of dicts with:
        { "rule_id": str, "evidence": str, "custom_description": Optional[str] }
        """
        unique_rules_seen = set()
        deduped_findings: List[Dict[str, Any]] = []
        total_score = 0
        has_critical_finding = False
        has_high_finding = False
        
        for item in raw_findings:
            rule_id = item.get("rule_id")
            if not rule_id or rule_id in unique_rules_seen:
                continue
                
            rule_def: RuleDefinition = SECURITY_RULES.get(rule_id)
            if not rule_def:
                # Custom or dynamic rule fallback
                rule_def = RuleDefinition(
                    rule_id=rule_id,
                    category=item.get("category", "CUSTOM"),
                    severity=item.get("severity", "MEDIUM"),
                    score_contribution=item.get("score_contribution", 20),
                    title=item.get("title", rule_id),
                    description=item.get("description", "Security rule triggered.")
                )
                
            unique_rules_seen.add(rule_id)
            score_contrib = rule_def.score_contribution
            total_score += score_contrib
            
            if rule_def.severity == "CRITICAL":
                has_critical_finding = True
            elif rule_def.severity == "HIGH":
                has_high_finding = True
                
            deduped_findings.append({
                "rule_id": rule_def.rule_id,
                "category": rule_def.category,
                "severity": rule_def.severity,
                "title": rule_def.title,
                "description": item.get("custom_description") or rule_def.description,
                "evidence": item.get("evidence", "Triggered by security analyzer."),
                "score_contribution": score_contrib
            })

        # Cap score at 100
        final_risk_score = min(100, total_score)
        
        # Determine Severity Tier
        if has_critical_finding or final_risk_score > settings.RISK_HIGH_MAX:
            severity = "CRITICAL"
        elif has_high_finding or final_risk_score > settings.RISK_MEDIUM_MAX:
            severity = "HIGH"
        elif final_risk_score > settings.RISK_LOW_MAX:
            severity = "MEDIUM"
        else:
            severity = "LOW"
            
        # Determine Zero-Trust Policy Decision
        if severity == "CRITICAL":
            decision = "BLOCK"
            status = "BLOCKED"
            recommendation = "CRITICAL THREAT DETECTED: Isolate in quarantine immediately and alert SOC team. Do not allow file into trusted storage."
        elif severity == "HIGH":
            decision = "QUARANTINE"
            status = "QUARANTINED"
            recommendation = "HIGH RISK DETECTED: File failed identity or structural integrity checks. Isolated in quarantine storage."
        elif severity == "MEDIUM":
            # If medium risk contains structural or identity anomalies, quarantine it
            decision = "QUARANTINE"
            status = "QUARANTINED"
            recommendation = "SUSPICIOUS CHARACTERISTICS: File exhibits non-standard characteristics. Retained in quarantine for administrator review."
        else:
            decision = "ALLOW"
            status = "SAFE"
            recommendation = "VERIFIED SAFE: File passed all Zero-Trust identity, structural, and content validations. Eligible for trusted storage."

        return RiskAssessmentResult(
            risk_score=final_risk_score,
            severity=severity,
            decision=decision,
            status=status,
            findings=deduped_findings,
            recommendation=recommendation
        )

