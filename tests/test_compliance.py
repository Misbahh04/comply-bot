import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.compliance.validator import (
    build_insufficient_evidence_verdict,
    has_sufficient_evidence,
    validate_verdict,
)
from app.models.compliance import ComplianceClassification, EvidenceItem


def _sample_evidence(score: float = 0.85) -> list[EvidenceItem]:
    return [
        EvidenceItem(
            doc_id="doc1",
            doc_name="security_policy.pdf",
            page_number=4,
            section_heading="3.2 Public Wi-Fi",
            clause_ref="3.2",
            excerpt="Employees must use the corporate VPN when connecting over public Wi-Fi.",
            relevance_score=score,
        )
    ]


def test_insufficient_evidence_fallback():
    assert has_sufficient_evidence([]) is False
    assert has_sufficient_evidence(_sample_evidence(0.10)) is False
    verdict = build_insufficient_evidence_verdict([])
    assert verdict.classification == ComplianceClassification.INSUFFICIENT_EVIDENCE
    assert verdict.requires_human_review is True


def test_validate_verdict_requires_approval():
    raw = {
        "classification": "REQUIRES APPROVAL",
        "explanation": "International travel with company devices requires Security approval.",
        "recommended_next_steps": ["Submit a travel request to InfoSec."],
        "warnings": [],
        "conflicts_detected": [],
        "requires_human_review": False,
    }
    verdict = validate_verdict(raw, _sample_evidence(0.88))
    assert verdict.classification == ComplianceClassification.REQUIRES_APPROVAL
    assert verdict.requires_human_review is False
    assert len(verdict.evidence) == 1


def test_validate_verdict_escalates_conflicts():
    raw = {
        "classification": "COMPLIANT",
        "explanation": "Conflicting clauses found.",
        "recommended_next_steps": ["Ask HR."],
        "warnings": [],
        "conflicts_detected": ["Policy A allows 5 days; Policy B caps at 2 days."],
        "requires_human_review": False,
    }
    verdict = validate_verdict(raw, _sample_evidence(0.80))
    assert verdict.requires_human_review is True
    assert len(verdict.conflicts_detected) == 1
