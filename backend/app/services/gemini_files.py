import mimetypes
import time
from typing import Optional

from ..core.config import settings

_genai_client = None
_cache: dict[int, object] = {}


def _ensure_client():
    global _genai_client
    if _genai_client is None:
        try:
            import google.generativeai as genai
        except Exception as e:  # pragma: no cover
            raise RuntimeError(f"google-generativeai not available: {e}")
        if not settings.google_api_key:
            raise RuntimeError("GOOGLE_API_KEY is not set for Gemini File API")
        genai.configure(api_key=settings.google_api_key)
        _genai_client = genai
    return _genai_client


def _normalize_model_name(name: str) -> str:
    if name.startswith("models/") or name.startswith("tunedModels/"):
        return name
    return f"models/{name}"


def upload_and_wait(
    document_path: str,
    content_type: Optional[str] = None,
    cache_key: Optional[int] = None,
):
    genai = _ensure_client()
    mime = (
        content_type
        or mimetypes.guess_type(document_path)[0]
        or "application/octet-stream"
    )

    file = genai.upload_file(path=document_path, mime_type=mime)

    # Wait for processing
    for _ in range(120):  # up to ~60s (0.5s * 120)
        f = genai.get_file(file.name)
        state = getattr(f, "state", None) or f.__dict__.get("state")
        if state in ("ACTIVE", "READY"):  # READY in older versions
            if cache_key is not None:
                _cache[cache_key] = f
            return f
        if state == "FAILED":
            raise RuntimeError("Gemini file processing failed")
        time.sleep(0.5)
    raise TimeoutError("Timed out waiting for Gemini to process file")


def get_or_upload_file(
    document_id: int,
    document_path: str,
    content_type: Optional[str] = None,
):
    f = _cache.get(document_id)
    if f is not None:
        return f
    return upload_and_wait(document_path, content_type=content_type, cache_key=document_id)


def _direct_text_answer(model_name: str, question: str, text: str) -> str:
    genai = _ensure_client()
    model = genai.GenerativeModel(model_name)
    instructions = (
        "You are a helpful assistant. Answer using ONLY the provided text. "
        "If the answer is not in the document, say you don't know."
    )
    prompt = f"{instructions}\n\nDocument:\n{text}\n\nQuestion: {question}"
    resp = model.generate_content(prompt)
    return resp.text or "(No response)"


def ask_with_file(
    document_id: int,
    document_path: str,
    question: str,
    content_type: Optional[str] = None,
) -> str:
    from .text_extraction import extract_text_from_file

    genai = _ensure_client()
    model_name = _normalize_model_name(settings.gemini_model)

    # Try to extract text for supported document types
    file_ext = document_path.lower().split('.')[-1]
    supported_text_types = ["txt", "pdf", "doc", "docx", "xlsx", "xls"]

    if file_ext in supported_text_types:
        try:
            text, _ = extract_text_from_file(document_path, content_type)
            # Limit text size to stay within context limits
            max_chars = 200_000
            if len(text) > max_chars:
                text = text[:max_chars] + "\n[Text truncated due to length]"
            return _direct_text_answer(model_name, question, text)
        except Exception:
            # Fall back to File API if text extraction fails
            pass

    # Use File API for unsupported types or when text extraction fails
    f = get_or_upload_file(document_id, document_path, content_type)
    model = genai.GenerativeModel(model_name)
    instructions = (
        "You are a helpful assistant. Answer using ONLY the provided file. "
        "If the answer is not in the file, say you don't know."
    )
    prompt = f"{instructions}\n\nQuestion: {question}"
    resp = model.generate_content([f, {"text": prompt}])
    return resp.text or "(No response)"
