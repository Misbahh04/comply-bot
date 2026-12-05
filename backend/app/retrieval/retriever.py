from app.core.config import settings
from app.models.compliance import EvidenceItem
from app.retrieval.reranker import rerank_candidates
from app.retrieval.vector_store import query_chunks


def retrieve_relevant_policies(
    query: str,
    doc_ids: list[str] | None = None,
    top_k_retrieval: int | None = None,
    top_k_rerank: int | None = None,
) -> list[EvidenceItem]:
    """Two-stage retrieval: semantic search followed by cross-encoder reranking."""
    k_ret = top_k_retrieval or settings.TOP_K_RETRIEVAL
    k_rerank = top_k_rerank or settings.TOP_K_RERANK

    candidates = query_chunks(query_text=query, top_k=k_ret, doc_ids=doc_ids)
    if not candidates:
        return []

    reranked = rerank_candidates(query=query, candidates=candidates, top_n=k_rerank)

    evidence: list[EvidenceItem] = []
    for item in reranked:
        meta = item["metadata"]
        clause_ref = meta.get("clause_ref") or None
        evidence.append(
            EvidenceItem(
                doc_id=meta["doc_id"],
                doc_name=meta["doc_name"],
                page_number=int(meta["page_number"]),
                section_heading=meta.get("section_heading", "General"),
                clause_ref=clause_ref,
                excerpt=item["text"],
                relevance_score=item["rerank_score"],
            )
        )
    return evidence
