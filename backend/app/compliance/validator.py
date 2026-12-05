from app.core.config import settings
from app.models.compliance import (
    ComplianceClassification,
    ComplianceVerdict,
    EvidenceItem,
)


def has_sufficient_evidence(evidence: list[EvidenceItem]) -> bool:
    """Return True if at least one retrieved clause meets the minimum relevance threshold."""
    if not evidence:
        return False
    return max(item.relevance_score for item in evidence) >= settings.MIN_RELEVANCE_SCORE


def build_insufficient_evidence_verdict(
    evidence: list[EvidenceItem],
    reason: str | None = None,
) -> ComplianceVerdict:
    """Return a safe fallback verdict when policy evidence is missing or too weak."""
    default_reason = (
        "No sufficiently relevant policy clauses were found in the uploaded documents "
        "to reliably evaluate this proposed action."
    )
    return ComplianceVerdict(
        classification=ComplianceClassification.INSUFFICIENT_EVIDENCE,
        explanation=reason or default_reason,
        evidence=evidence,
        recommended_next_steps=[
            "Upload the relevant company policy PDF if it is not yet indexed.",
            "Consult HR, Legal, or your Compliance Officer for manual review.",
        ],
        warnings=[
            "Automated compliance verification could not be completed due to insufficient policy evidence."
        ],
        conflicts_detected=[],
        requires_human_review=True,
    )


def validate_verdict(
    raw_verdict: dict,
    evidence: list[EvidenceItem],
) -> ComplianceVerdict:
    """Validate and normalize the LLM output against retrieved evidence."""
    raw_class = str(raw_verdict.get("classification", "")).strip().upper()
    valid_map = {c.value: c for c in ComplianceClassification}
    classification = valid_map.get(raw_class, ComplianceClassification.INSUFFICIENT_EVIDENCE)

    explanation = str(raw_verdict.get("explanation", "")).strip()
    if not explanation:
        explanation = "No explanation was provided by the assessment engine."

    next_steps = [str(s) for s in raw_verdict.get("recommended_next_steps", []) if str(s).strip()]
    warnings = [str(w) for w in raw_verdict.get("warnings", []) if str(w).strip()]
    conflicts = [str(c) for c in raw_verdict.get("conflicts_detected", []) if str(c).strip()]
    requires_review = bool(raw_verdict.get("requires_human_review", False))

    if conflicts or classification == ComplianceClassification.INSUFFICIENT_EVIDENCE:
        requires_review = True

    if evidence and max(e.relevance_score for e in evidence) < 0.45:
        warnings.append(
            "Retrieved policy clauses had moderate-to-low relevance scores; verify citations manually."
        )

    return ComplianceVerdict(
        classification=classification,
        explanation=explanation,
        evidence=evidence,
        recommended_next_steps=next_steps,
        warnings=warnings,
        conflicts_detected=conflicts,
        requires_human_review=requires_review,
    )
