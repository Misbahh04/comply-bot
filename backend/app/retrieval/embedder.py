from functools import lru_cache
from sentence_transformers import SentenceTransformer

from app.core.config import settings
from app.core.logging import logger


@lru_cache(maxsize=1)
def _get_embedding_model() -> SentenceTransformer:
    logger.info("Loading embedding model: %s", settings.EMBEDDING_MODEL)
    return SentenceTransformer(settings.EMBEDDING_MODEL)


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Generate normalized vector embeddings for a list of texts."""
    if not texts:
        return []
    model = _get_embedding_model()
    vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return vectors.tolist()


def embed_query(query: str) -> list[float]:
    """Generate a normalized vector embedding for a single query string."""
    return embed_texts([query])[0]
