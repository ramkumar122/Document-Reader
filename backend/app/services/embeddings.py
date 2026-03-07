import hashlib
import random
from typing import List

from ..core.config import settings

_genai_embeddings_client = None


def pseudo_embedding(text: str, dim: int = 384) -> List[float]:
    # Deterministic pseudo-embedding based on text hash
    h = hashlib.sha256(text.encode("utf-8")).hexdigest()
    seed = int(h[:16], 16)
    rng = random.Random(seed)
    return [rng.uniform(-1, 1) for _ in range(dim)]


def _ensure_gemini_embeddings_client():
    global _genai_embeddings_client
    if _genai_embeddings_client is None:
        try:
            import google.generativeai as genai
        except Exception as e:  # pragma: no cover
            raise RuntimeError(f"google-generativeai not available: {e}")
        if not settings.google_api_key:
            raise RuntimeError(
                "GOOGLE_API_KEY is not set for Gemini embeddings",
            )
        genai.configure(api_key=settings.google_api_key)
        _genai_embeddings_client = genai
    return _genai_embeddings_client


def _normalize_model_name(name: str) -> str:
    if name.startswith("models/") or name.startswith("tunedModels/"):
        return name
    return f"models/{name}"


def gemini_embedding(text: str) -> List[float]:
    genai = _ensure_gemini_embeddings_client()
    model = _normalize_model_name(settings.gemini_embedding_model)
    resp = genai.embed_content(model=model, content=text)
    vec = resp.get("embedding") or resp.get("data", [{}])[0].get("embedding")
    if not vec:
        raise RuntimeError("Failed to get embedding from Gemini")
    return list(map(float, vec))


def get_embedding(text: str) -> List[float]:
    provider = settings.embeddings_provider.lower()
    if provider == "gemini":
        return gemini_embedding(text)
    # default stub
    return pseudo_embedding(text)


def get_embeddings_batch(
    texts: List[str],
    batch_size: int = 50,
) -> List[List[float]]:
    """Batch embed for efficient indexing of large docs (e.g. 100k+ chunks)."""
    provider = settings.embeddings_provider.lower()
    out: List[List[float]] = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        if provider == "gemini":
            for t in batch:
                out.append(gemini_embedding(t))
        else:
            for t in batch:
                out.append(pseudo_embedding(t))
    return out
