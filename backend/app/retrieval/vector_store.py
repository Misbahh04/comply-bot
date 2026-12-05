import json
from pathlib import Path
import numpy as np

from app.core.config import settings
from app.core.logging import logger
from app.models.document import PolicyChunk
from app.retrieval.embedder import embed_query, embed_texts


def _store_path() -> Path:
    settings.ensure_directories()
    return settings.VECTORDB_DIR / "vectors.json"


def _load_store() -> list[dict]:
    path = _store_path()
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        logger.warning("Failed to load vector store: %s", exc)
        return []


def _save_store(items: list[dict]) -> None:
    _store_path().write_text(json.dumps(items), encoding="utf-8")


def add_chunks(chunks: list[PolicyChunk]) -> int:
    """Embed and store PolicyChunks in the lightweight JSON+NumPy store."""
    if not chunks:
        return 0

    texts = [c.text for c in chunks]
    embeddings = embed_texts(texts)

    store = _load_store()
    for chunk, vec in zip(chunks, embeddings):
        store.append(
            {
                "id": chunk.chunk_id,
                "text": chunk.text,
                "embedding": vec,
                "metadata": {
                    "doc_id": chunk.doc_id,
                    "doc_name": chunk.doc_name,
                    "page_number": chunk.page_number,
                    "section_heading": chunk.section_heading,
                    "clause_ref": chunk.clause_ref or "",
                },
            }
        )
    _save_store(store)
    logger.info("Indexed %d chunks into vector store", len(chunks))
    return len(chunks)


def query_chunks(
    query_text: str,
    top_k: int = 12,
    doc_ids: list[str] | None = None,
) -> list[dict]:
    """Retrieve top-K candidate chunks by cosine similarity."""
    store = _load_store()
    if doc_ids:
        allowed = set(doc_ids)
        store = [item for item in store if item["metadata"].get("doc_id") in allowed]

    if not store:
        return []

    q_vec = np.array(embed_query(query_text), dtype=np.float32)
    q_norm = np.linalg.norm(q_vec)
    if q_norm == 0:
        return []
    q_vec = q_vec / q_norm

    mat = np.array([item["embedding"] for item in store], dtype=np.float32)
    norms = np.linalg.norm(mat, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    mat = mat / norms

    sims = mat @ q_vec
    top_indices = np.argsort(sims)[::-1][:top_k]

    candidates: list[dict] = []
    for idx in top_indices:
        item = store[int(idx)]
        similarity = max(0.0, min(1.0, float(sims[int(idx)])))
        candidates.append(
            {
                "text": item["text"],
                "metadata": item["metadata"],
                "similarity": similarity,
            }
        )
    return candidates


def delete_by_doc_id(doc_id: str) -> None:
    """Remove all vector chunks belonging to a document."""
    store = _load_store()
    filtered = [item for item in store if item["metadata"].get("doc_id") != doc_id]
    if len(filtered) != len(store):
        _save_store(filtered)
        logger.info("Removed vectors for doc_id=%s", doc_id)
