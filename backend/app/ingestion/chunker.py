import re
import uuid
from app.ingestion.pdf_parser import ParsedBlock, ParsedDocument
from app.models.document import PolicyChunk


SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")


def _estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def _split_long_text(text: str, max_chars: int, overlap_chars: int) -> list[str]:
    """Split an oversized block along sentence boundaries with overlap."""
    sentences = SENTENCE_SPLIT_RE.split(text)
    chunks: list[str] = []
    current: list[str] = []
    current_len = 0

    for sent in sentences:
        sent = sent.strip()
        if not sent:
            continue
        if current_len + len(sent) + 1 > max_chars and current:
            joined = " ".join(current)
            chunks.append(joined)
            # Keep trailing sentences for overlap
            overlap_buf: list[str] = []
            overlap_len = 0
            for prev in reversed(current):
                if overlap_len + len(prev) + 1 <= overlap_chars:
                    overlap_buf.insert(0, prev)
                    overlap_len += len(prev) + 1
                else:
                    break
            current = overlap_buf
            current_len = overlap_len
        current.append(sent)
        current_len += len(sent) + 1

    if current:
        chunks.append(" ".join(current))
    return chunks


def chunk_document(
    parsed: ParsedDocument,
    doc_id: str,
    max_chars: int = 1200,
    overlap_chars: int = 180,
) -> list[PolicyChunk]:
    """Convert parsed PDF blocks into semantically coherent PolicyChunks."""
    chunks: list[PolicyChunk] = []
    buffer: list[str] = []
    buffer_len = 0
    active_page = 1
    active_section = "General"
    active_clause: str | None = None

    def flush_buffer() -> None:
        nonlocal buffer, buffer_len
        if not buffer:
            return
        combined = "\n\n".join(buffer).strip()
        if not combined:
            buffer = []
            buffer_len = 0
            return

        for part in _split_long_text(combined, max_chars=max_chars, overlap_chars=overlap_chars):
            chunks.append(
                PolicyChunk(
                    chunk_id=f"{doc_id}_{uuid.uuid4().hex[:10]}",
                    doc_id=doc_id,
                    doc_name=parsed.filename,
                    page_number=active_page,
                    section_heading=active_section,
                    clause_ref=active_clause,
                    text=part,
                    token_estimate=_estimate_tokens(part),
                )
            )
        buffer = []
        buffer_len = 0

    for block in parsed.blocks:
        # Flush when section changes so clauses from different sections don't bleed together
        if block.is_heading and buffer:
            flush_buffer()

        if not buffer:
            active_page = block.page_number
            active_section = block.section_heading
            active_clause = block.clause_ref

        if buffer_len + len(block.text) + 2 > max_chars and buffer:
            flush_buffer()
            active_page = block.page_number
            active_section = block.section_heading
            active_clause = block.clause_ref

        buffer.append(block.text)
        buffer_len += len(block.text) + 2

    flush_buffer()
    return chunks
