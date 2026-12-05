from app.core.config import settings


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Generate vector embeddings via the configured API provider."""
    if not texts:
        return []

    provider = settings.LLM_PROVIDER

    if provider == "gemini":
        if not settings.GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY is not set.")
        from google import genai

        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        result = client.models.embed_content(
            model=settings.EMBEDDING_MODEL,
            contents=texts,
        )
        return [list(emb.values) for emb in result.embeddings]

    if provider == "openai":
        if not settings.OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY is not set.")
        from openai import OpenAI

        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        model = (
            settings.EMBEDDING_MODEL
            if settings.EMBEDDING_MODEL.startswith("text-embedding")
            else "text-embedding-3-small"
        )
        resp = client.embeddings.create(model=model, input=texts)
        return [item.embedding for item in resp.data]

    if provider == "ollama":
        import httpx

        vectors: list[list[float]] = []
        with httpx.Client(timeout=60.0) as client:
            for text in texts:
                resp = client.post(
                    f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/embeddings",
                    json={"model": settings.LLM_MODEL, "prompt": text},
                )
                resp.raise_for_status()
                vectors.append(resp.json()["embedding"])
        return vectors

    raise ValueError(f"Unsupported LLM_PROVIDER for embeddings: {provider}")


def embed_query(query: str) -> list[float]:
    """Generate a vector embedding for a single query string."""
    return embed_texts([query])[0]
