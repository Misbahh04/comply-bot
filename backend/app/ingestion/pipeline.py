import json
import uuid
from pathlib import Path

from app.core.config import settings
from app.core.logging import logger
from app.ingestion.chunker import chunk_document
from app.ingestion.pdf_parser import parse_pdf
from app.models.document import DocumentMetadata, PolicyChunk
from app.retrieval.vector_store import add_chunks, delete_by_doc_id


def _load_registry() -> dict[str, dict]:
    """Load document metadata registry from disk."""
    meta_path = settings.METADATA_FILE
    if not meta_path.exists():
        return {}
    try:
        return json.loads(meta_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        logger.warning("Failed to read metadata registry: %s", exc)
        return {}


def _save_registry(registry: dict[str, dict]) -> None:
    """Persist document metadata registry to disk."""
    settings.ensure_directories()
    settings.METADATA_FILE.write_text(
        json.dumps(registry, indent=2, default=str),
        encoding="utf-8",
    )


def list_documents() -> list[DocumentMetadata]:
    """Return all indexed policy documents."""
    registry = _load_registry()
    return [DocumentMetadata(**item) for item in registry.values()]


def get_document(doc_id: str) -> DocumentMetadata | None:
    """Return metadata for a single document by ID."""
    registry = _load_registry()
    item = registry.get(doc_id)
    return DocumentMetadata(**item) if item else None


def ingest_pdf_bytes(filename: str, content: bytes) -> tuple[DocumentMetadata, list[PolicyChunk]]:
    """Save an uploaded PDF, parse it, chunk it, and register its metadata."""
    settings.ensure_directories()
    doc_id = uuid.uuid4().hex[:12]
    safe_name = Path(filename).name
    dest_path = settings.UPLOAD_DIR / f"{doc_id}_{safe_name}"
    dest_path.write_bytes(content)

    try:
        parsed = parse_pdf(dest_path)
        chunks = chunk_document(parsed, doc_id=doc_id)
        add_chunks(chunks)
    except Exception:
        dest_path.unlink(missing_ok=True)
        raise

    metadata = DocumentMetadata(
        doc_id=doc_id,
        filename=safe_name,
        page_count=parsed.page_count,
        chunk_count=len(chunks),
        sections=parsed.sections[:50],
        status="indexed",
    )

    registry = _load_registry()
    registry[doc_id] = metadata.model_dump(mode="json")
    _save_registry(registry)

    logger.info(
        "Ingested '%s' (doc_id=%s, pages=%d, chunks=%d)",
        safe_name,
        doc_id,
        parsed.page_count,
        len(chunks),
    )
    return metadata, chunks


def delete_document(doc_id: str) -> bool:
    """Delete a document's PDF file and metadata entry."""
    registry = _load_registry()
    item = registry.pop(doc_id, None)
    if not item:
        return False

    _save_registry(registry)
    delete_by_doc_id(doc_id)
    for pdf_file in settings.UPLOAD_DIR.glob(f"{doc_id}_*"):
        pdf_file.unlink(missing_ok=True)

    logger.info("Deleted document doc_id=%s (%s)", doc_id, item.get("filename"))
    return True
