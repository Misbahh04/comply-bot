from functools import lru_cache
import chromadb

from app.core.config import settings
from app.core.logging import logger
from app.models.document import PolicyChunk
from app.retrieval.embedder import embed_query, embed_texts

COLLECTION_NAME = "company_policies"


@lru_cache(maxsize=1)
def _get_collection():
    settings.ensure_directories()
    client = chromadb.PersistentClient(path=str(settings.VECTORDB_DIR))
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


def add_chunks(chunks: list[PolicyChunk]) -> int:
    """Embed and store PolicyChunks in ChromaDB."""
    if not chunks:
        return 0

    collection = _get_collection()
    texts = [c.text for c in chunks]
    embeddings = embed_texts(texts)
    ids = [c.chunk_id for c in chunks]
    metadatas = [
        {
            "doc_id": c.doc_id,
            "doc_name": c.doc_name,
            "page_number": c.page_number,
            "section_heading": c.section_heading,
            "clause_ref": c.clause_ref or "",
        }
        for c in chunks
    ]

    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas,
    )
    logger.info("Indexed %d chunks into vector store", len(chunks))
    return len(chunks)


def query_chunks(
    query_text: str,
    top_k: int = 12,
    doc_ids: list[str] | None = None,
) -> list[dict]:
    """Retrieve top-K candidate chunks by semantic similarity."""
    collection = _get_collection()
    count = collection.count()
    if count == 0:
        return []

    n_results = min(top_k, count)
    query_vec = embed_query(query_text)
    where_filter = {"doc_id": {"$in": doc_ids}} if doc_ids else None

    results = collection.query(
        query_embeddings=[query_vec],
        n_results=n_results,
        where=where_filter,
        include=["documents", "metadatas", "distances"],
    )

    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    dists = results.get("distances", [[]])[0]

    candidates: list[dict] = []
    for text, meta, dist in zip(docs, metas, dists):
        similarity = max(0.0, min(1.0, 1.0 - float(dist)))
        candidates.append(
            {
                "text": text,
                "metadata": meta,
                "similarity": similarity,
            }
        )
    return candidates


def delete_by_doc_id(doc_id: str) -> None:
    """Remove all vector chunks belonging to a document."""
    collection = _get_collection()
    collection.delete(where={"doc_id": doc_id})
    logger.info("Removed vectors for doc_id=%s", doc_id)
