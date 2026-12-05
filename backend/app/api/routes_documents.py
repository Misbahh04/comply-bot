from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.ingestion.pipeline import (
    delete_document,
    get_document,
    ingest_pdf_bytes,
    list_documents,
)
from app.models.document import DocumentListResponse, DocumentMetadata

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload", response_model=DocumentMetadata, status_code=status.HTTP_201_CREATED)
async def upload_policy_pdf(file: UploadFile = File(...)) -> DocumentMetadata:
    """Upload and process a company policy PDF."""
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files (.pdf) are supported.",
        )

    content = await file.read()
    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    try:
        metadata, _chunks = ingest_pdf_bytes(file.filename, content)
        return metadata
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process PDF: {exc}",
        ) from exc


@router.get("", response_model=DocumentListResponse)
async def get_all_documents() -> DocumentListResponse:
    """List all uploaded policy documents."""
    docs = list_documents()
    return DocumentListResponse(documents=docs, total_count=len(docs))


@router.get("/{doc_id}", response_model=DocumentMetadata)
async def get_document_by_id(doc_id: str) -> DocumentMetadata:
    """Get metadata for a specific policy document."""
    doc = get_document(doc_id)
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
    return doc


@router.delete("/{doc_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_document(doc_id: str) -> None:
    """Delete a policy document and its metadata."""
    if not delete_document(doc_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
