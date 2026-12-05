import math
from functools import lru_cache
from sentence_transformers import CrossEncoder

from app.core.config import settings
from app.core.logging import logger


@lru_cache(maxsize=1)
def _get_reranker() -> CrossEncoder:
    logger.info("Loading reranker model: %s", settings.RERANKER_MODEL)
    return CrossEncoder(settings.RERANKER_MODEL)


def _sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(-20.0, min(20.0, x))))


def rerank_candidates(
    query: str,
    candidates: list[dict],
    top_n: int = 5,
) -> list[dict]:
    """Rerank retrieved policy chunks using a cross-encoder for higher precision."""
    if not candidates:
        return []

    reranker = _get_reranker()
    pairs = [(query, c["text"]) for c in candidates]
    raw_scores = reranker.predict(pairs)

    scored: list[dict] = []
    for candidate, raw in zip(candidates, raw_scores):
        item = dict(candidate)
        item["rerank_score"] = round(_sigmoid(float(raw)), 4)
        scored.append(item)

    scored.sort(key=lambda x: x["rerank_score"], reverse=True)
    return scored[:top_n]
