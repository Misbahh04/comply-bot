from enum import Enum
from pydantic import BaseModel, Field


class ComplianceClassification(str, Enum):
    COMPLIANT = "COMPLIANT"
    NON_COMPLIANT = "NON-COMPLIANT"
    REQUIRES_APPROVAL = "REQUIRES APPROVAL"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"


class EvidenceItem(BaseModel):
    """A single policy clause supporting the compliance verdict."""

    doc_id: str
    doc_name: str
    page_number: int
    section_heading: str
    clause_ref: str | None = None
    excerpt: str
    relevance_score: float = Field(default=0.0, ge=0.0, le=1.0)


class ComplianceCheckRequest(BaseModel):
    """Request payload for evaluating a proposed employee action."""

    proposed_action: str = Field(..., min_length=5, max_length=3000)
    department: str | None = None
    doc_ids: list[str] | None = Field(
        default=None,
        description="Optional list of document IDs to restrict the search scope.",
    )


class ComplianceVerdict(BaseModel):
    """Structured, evidence-backed compliance assessment result."""

    classification: ComplianceClassification
    explanation: str
    evidence: list[EvidenceItem] = Field(default_factory=list)
    recommended_next_steps: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    conflicts_detected: list[str] = Field(default_factory=list)
    requires_human_review: bool = False


class PolicyQuestionRequest(BaseModel):
    """Request payload for natural-language policy Q&A."""

    question: str = Field(..., min_length=3, max_length=2000)
    doc_ids: list[str] | None = None


class PolicyQuestionResponse(BaseModel):
    """Evidence-backed answer to a policy question."""

    answer: str
    evidence: list[EvidenceItem] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
