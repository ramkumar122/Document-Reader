from pydantic import BaseModel
from typing import List, Optional


class QARequest(BaseModel):
    question: str
    document_ids: Optional[List[int]] = None
    top_k: int = 4


class Citation(BaseModel):
    document_id: int
    chunk_id: int
    score: float
    snippet: str
    page_range: Optional[str] = None  # e.g. "3" or "3-5" for citations


class QAResponse(BaseModel):
    answer: str
    citations: List[Citation]


class AskDirectRequest(BaseModel):
    question: str
