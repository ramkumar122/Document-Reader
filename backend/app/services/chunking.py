from typing import List, Tuple


def simple_chunk(text: str, max_tokens: int = 400, overlap: int = 40) -> List[str]:
    words = text.split()
    chunks: List[str] = []
    start = 0
    while start < len(words):
        end = min(len(words), start + max_tokens)
        chunk = " ".join(words[start:end])
        if chunk:
            chunks.append(chunk)
        if end == len(words):
            break
        start = end - overlap
        if start < 0:
            start = 0
    return chunks


def page_aware_chunk(
    pages: List[Tuple[int, str]],
    max_tokens: int = 512,
    overlap: int = 50,
) -> List[Tuple[str, str]]:
    """
    Returns [(chunk_text, page_range), ...]. Page range is e.g. "3", "3-5" for citations.
    Keeps page boundaries when possible; splits long pages with overlap.
    """
    result: List[Tuple[str, str]] = []
    for page_num, text in pages:
        if not text.strip():
            continue
        words = text.split()
        start = 0
        while start < len(words):
            end = min(len(words), start + max_tokens)
            chunk = " ".join(words[start:end])
            if chunk.strip():
                result.append((chunk.strip(), str(page_num)))
            if end == len(words):
                break
            start = end - overlap
            if start < 0:
                start = 0
    return result
