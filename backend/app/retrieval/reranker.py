import re

TOKEN_RE = re.compile(r"[a-z0-9]+")


def _tokenize(text: str) -> set[str]:
    return set(TOKEN_RE.findall(text.lower()))


def rerank_candidates(
    query: str,
    candidates: list[dict],
    top_n: int = 5,
) -> list[dict]:
    """Lightweight hybrid reranker combining semantic similarity with keyword overlap."""
    if not candidates:
        return []

    query_tokens = _tokenize(query)
    scored: list[dict] = []

    for candidate in candidates:
        item = dict(candidate)
        sem_score = float(item.get("similarity", 0.0))
        doc_tokens = _tokenize(item.get("text", ""))
        overlap = (
            len(query_tokens & doc_tokens) / max(1, len(query_tokens))
            if query_tokens
            else 0.0
        )
        hybrid = round(min(1.0, 0.75 * sem_score + 0.25 * overlap), 4)
        item["rerank_score"] = hybrid
        scored.append(item)

    scored.sort(key=lambda x: x["rerank_score"], reverse=True)
    return scored[:top_n]
