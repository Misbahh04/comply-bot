import re
from dataclasses import dataclass, field
from pathlib import Path
import fitz  # PyMuPDF


CLAUSE_PATTERN = re.compile(r"^(\d+(?:\.\d+){0,3})\s+(.+)$")


@dataclass
class ParsedBlock:
    """A logical block of text extracted from a PDF page."""

    page_number: int
    section_heading: str
    clause_ref: str | None
    text: str
    is_heading: bool = False


@dataclass
class ParsedDocument:
    """Full structured extraction of a policy PDF."""

    filename: str
    page_count: int
    blocks: list[ParsedBlock] = field(default_factory=list)
    sections: list[str] = field(default_factory=list)


def _is_likely_heading(text: str, font_size: float, median_size: float, is_bold: bool) -> bool:
    """Heuristic to detect section headings in policy PDFs."""
    stripped = text.strip()
    if not stripped or len(stripped) > 140:
        return False
    if CLAUSE_PATTERN.match(stripped) and (is_bold or font_size >= median_size):
        return True
    if font_size >= median_size * 1.15:
        return True
    if is_bold and len(stripped.split()) <= 12 and not stripped.endswith("."):
        return True
    return False


def parse_pdf(file_path: Path) -> ParsedDocument:
    """Extract text from a PDF while preserving page numbers, headings, and clause references."""
    doc = fitz.open(file_path)
    try:
        page_count = len(doc)
        if page_count == 0:
            raise ValueError(f"PDF '{file_path.name}' contains no pages.")

        # Estimate median body font size across the first few pages
        font_sizes: list[float] = []
        for page in doc[: min(5, page_count)]:
            page_dict = page.get_text("dict")
            for block in page_dict.get("blocks", []):
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        if span.get("text", "").strip():
                            font_sizes.append(span.get("size", 11.0))

        font_sizes.sort()
        median_size = font_sizes[len(font_sizes) // 2] if font_sizes else 11.0

        blocks: list[ParsedBlock] = []
        sections_seen: list[str] = []
        current_heading = "General"
        current_clause: str | None = None

        for page_idx, page in enumerate(doc, start=1):
            page_dict = page.get_text("dict")
            for block in page_dict.get("blocks", []):
                if block.get("type", 0) != 0:
                    continue  # skip images

                lines_text: list[str] = []
                max_span_size = 0.0
                any_bold = False

                for line in block.get("lines", []):
                    line_parts: list[str] = []
                    for span in line.get("spans", []):
                        txt = span.get("text", "")
                        if txt.strip():
                            line_parts.append(txt)
                            max_span_size = max(max_span_size, span.get("size", 11.0))
                            flags = span.get("flags", 0)
                            if flags & 16:  # bold flag in PyMuPDF
                                any_bold = True
                    if line_parts:
                        lines_text.append(" ".join(line_parts).strip())

                block_text = "\n".join(lines_text).strip()
                if not block_text:
                    continue

                first_line = lines_text[0]
                clause_match = CLAUSE_PATTERN.match(first_line)

                if _is_likely_heading(first_line, max_span_size, median_size, any_bold):
                    current_heading = first_line
                    current_clause = clause_match.group(1) if clause_match else None
                    if current_heading not in sections_seen:
                        sections_seen.append(current_heading)
                    blocks.append(
                        ParsedBlock(
                            page_number=page_idx,
                            section_heading=current_heading,
                            clause_ref=current_clause,
                            text=block_text,
                            is_heading=True,
                        )
                    )
                else:
                    if clause_match:
                        current_clause = clause_match.group(1)
                    blocks.append(
                        ParsedBlock(
                            page_number=page_idx,
                            section_heading=current_heading,
                            clause_ref=current_clause,
                            text=block_text,
                            is_heading=False,
                        )
                    )

        return ParsedDocument(
            filename=file_path.name,
            page_count=page_count,
            blocks=blocks,
            sections=sections_seen,
        )
    finally:
        doc.close()
