from typing import List
from ..schemas.qa import Citation
from ..core.config import settings

_genai_chat_client = None


def stub_generate_answer(question: str, contexts: List[str]) -> str:
    parts = []
    parts.append(f"Q: {question}")
    if contexts:
        parts.append("Context snippets:")
        for i, c in enumerate(contexts, 1):
            parts.append(f"[{i}] {c[:200]}{'...' if len(c) > 200 else ''}")
    parts.append("\nAnswer (stub): Based on the provided context, here's a synthesized response. Replace with real LLM provider.")
    return "\n".join(parts)


def _ensure_gemini_client():
    global _genai_chat_client
    if _genai_chat_client is None:
        try:
            import google.generativeai as genai
        except Exception as e:  # pragma: no cover
            raise RuntimeError(f"google-generativeai not available: {e}")
        if not settings.google_api_key:
            raise RuntimeError("GOOGLE_API_KEY is not set for Gemini LLM")
        genai.configure(api_key=settings.google_api_key)
        _genai_chat_client = genai
    return _genai_chat_client


def _normalize_model_name(name: str) -> str:
    if name.startswith("models/") or name.startswith("tunedModels/"):
        return name
    return f"models/{name}"


def gemini_generate_answer(question: str, contexts: List[str]) -> str:
    genai = _ensure_gemini_client()
    model = _normalize_model_name(settings.gemini_model)
    system = (
        "You are a helpful assistant answering questions strictly using the provided document context. "
        "Cite evidence with brief snippets and avoid fabrications. If unsure, say you don't know."
    )
    prompt = (
        f"System: {system}\n\n"
        f"Context:\n" + "\n\n".join([f"[{i+1}] {c}" for i, c in enumerate(contexts)]) + "\n\n"
        f"Question: {question}\n"
        f"Instructions: Provide a concise answer and list referenced snippet indices in parentheses."
    )
    resp = genai.GenerativeModel(model).generate_content(prompt)
    return resp.text or "(No response)"


def generate_answer(question: str, contexts: List[str]) -> str:
    provider = settings.llm_provider.lower()
    if provider == "gemini":
        return gemini_generate_answer(question, contexts)
    return stub_generate_answer(question, contexts)


def format_citations(raw: list[tuple[int, int, float, str]]) -> List[Citation]:
    return [Citation(document_id=d, chunk_id=c, score=s, snippet=txt[:200]) for d, c, s, txt in raw]
