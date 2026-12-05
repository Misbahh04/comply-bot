from fastapi import APIRouter, HTTPException, status

from app.compliance.engine import answer_policy_question, evaluate_compliance
from app.models.compliance import (
    ComplianceCheckRequest,
    ComplianceVerdict,
    PolicyQuestionRequest,
    PolicyQuestionResponse,
)

router = APIRouter(prefix="/compliance", tags=["Compliance"])


@router.post("/check", response_model=ComplianceVerdict)
async def check_action_compliance(request: ComplianceCheckRequest) -> ComplianceVerdict:
    """Evaluate a proposed employee action against uploaded company policies."""
    try:
        return await evaluate_compliance(request)
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Compliance evaluation failed: {exc}",
        ) from exc


@router.post("/ask", response_model=PolicyQuestionResponse)
async def ask_policy_question(request: PolicyQuestionRequest) -> PolicyQuestionResponse:
    """Ask a natural-language question about uploaded company policies."""
    try:
        return await answer_policy_question(request)
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Policy Q&A failed: {exc}",
        ) from exc
