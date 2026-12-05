from datetime import datetime, timezone
from pydantic import BaseModel, Field


class PolicyChunk(BaseModel):
    """A semantically chunked policy clause with full source traceability."""

    chunk_id: str
    doc_id: str
    doc_name: str
    page_number: int = Field(..., ge=1)
    section_heading: str = "General"
    clause_ref: str | None = None
    text: str
    token_estimate: int = 0


class DocumentMetadata(BaseModel):
    """Metadata for an uploaded and indexed company policy PDF."""

    doc_id: str
    filename: str
    page_count: int = Field(..., ge=1)
    chunk_count: int = Field(default=0, ge=0)
    sections: list[str] = Field(default_factory=list)
    uploaded_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = "indexed"


class DocumentListResponse(BaseModel):
    """Response wrapper for listing indexed policy documents."""

    documents: list[DocumentMetadata]
    total_count: int
