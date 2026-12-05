from app.compliance.llm_client import generate_json
from app.compliance.prompts import (
    COMPLIANCE_SYSTEM_PROMPT,
    QA_SYSTEM_PROMPT,
    format_evidence_context,
)
from app.compliance.validator import (
    build_insufficient_evidence_verdict,
    has_sufficient_evidence,
    validate_verdict,
)
from app.models.compliance import (
    ComplianceCheckRequest,
    ComplianceVerdict,
    PolicyQuestionRequest,
    PolicyQuestionResponse,
)
from app.retrieval.retriever import retrieve_relevant_policies


async def evaluate_compliance(request: ComplianceCheckRequest) -> ComplianceVerdict:
    """Retrieve relevant policy clauses, evaluate proposed action, and validate verdict."""
    evidence = retrieve_relevant_policies(
        query=request.proposed_action,
        doc_ids=request.doc_ids,
    )

    if not has_sufficient_evidence(evidence):
        return build_insufficient_evidence_verdict(evidence)

    context_block = format_evidence_context(evidence)
    dept_line = f"Employee Department: {request.department}\n" if request.department else ""
    user_prompt = (
        f"{dept_line}"
        f"Proposed Employee Action:\n{request.proposed_action}\n\n"
        f"Retrieved Company Policy Excerpts:\n{context_block}"
    )

    raw_verdict = await generate_json(
        system_prompt=COMPLIANCE_SYSTEM_PROMPT,
        user_prompt=user_prompt,
    )
    return validate_verdict(raw_verdict=raw_verdict, evidence=evidence)


async def answer_policy_question(request: PolicyQuestionRequest) -> PolicyQuestionResponse:
    """Answer a natural-language policy question grounded in retrieved clauses."""
    evidence = retrieve_relevant_policies(
        query=request.question,
        doc_ids=request.doc_ids,
    )

    if not has_sufficient_evidence(evidence):
        return PolicyQuestionResponse(
            answer=(
                "I could not find sufficiently relevant information in the uploaded policy "
                "documents to answer this question reliably. Please upload the relevant policy "
                "PDF or consult HR / Compliance."
            ),
            evidence=evidence,
            warnings=["Insufficient policy evidence retrieved."],
        )

    context_block = format_evidence_context(evidence)
    user_prompt = (
        f"Employee Question:\n{request.question}\n\n"
        f"Retrieved Company Policy Excerpts:\n{context_block}"
    )

    raw_resp = await generate_json(
        system_prompt=QA_SYSTEM_PROMPT,
        user_prompt=user_prompt,
    )
    return PolicyQuestionResponse(
        answer=str(raw_resp.get("answer", "")).strip() or "No answer generated.",
        evidence=evidence,
        warnings=[str(w) for w in raw_resp.get("warnings", []) if str(w).strip()],
    )
