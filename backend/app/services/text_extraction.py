from typing import Tuple


def extract_text_from_file(path: str, content_type: str | None = None) -> Tuple[str, str | None]:
    """
    Returns (text, page_range). For now supports text files; PDFs can be added via PyMuPDF/pdfplumber.
    """
    if content_type and content_type.startswith("text/") or path.lower().endswith(".txt"):
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read(), None
    # TODO: Add PDF support using PyMuPDF or pdfplumber
    raise ValueError("Unsupported file type for extraction (add PDF support)")
