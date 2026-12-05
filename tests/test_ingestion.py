import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.ingestion.chunker import chunk_document
from app.ingestion.pdf_parser import ParsedBlock, ParsedDocument


def test_chunk_document_preserves_sections_and_pages():
    parsed = ParsedDocument(
        filename="remote_work_policy.pdf",
        page_count=2,
        sections=["1.1 Eligibility", "2.1 International Remote Work"],
        blocks=[
            ParsedBlock(
                page_number=1,
                section_heading="1.1 Eligibility",
                clause_ref="1.1",
                text="1.1 Eligibility",
                is_heading=True,
            ),
            ParsedBlock(
                page_number=1,
                section_heading="1.1 Eligibility",
                clause_ref="1.1",
                text="Full-time employees may work remotely up to 2 days per week with manager approval.",
                is_heading=False,
            ),
            ParsedBlock(
                page_number=2,
                section_heading="2.1 International Remote Work",
                clause_ref="2.1",
                text="2.1 International Remote Work",
                is_heading=True,
            ),
            ParsedBlock(
                page_number=2,
                section_heading="2.1 International Remote Work",
                clause_ref="2.1",
                text="Working from outside the country of employment is strictly prohibited without HR and Security sign-off.",
                is_heading=False,
            ),
        ],
    )

    chunks = chunk_document(parsed, doc_id="doc123")
    assert len(chunks) == 2
    assert chunks[0].page_number == 1
    assert chunks[0].section_heading == "1.1 Eligibility"
    assert chunks[0].clause_ref == "1.1"
    assert chunks[1].page_number == 2
    assert chunks[1].section_heading == "2.1 International Remote Work"
    assert chunks[1].clause_ref == "2.1"
