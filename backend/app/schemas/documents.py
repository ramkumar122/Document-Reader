from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class DocumentOut(BaseModel):
    id: int
    filename: str
    content_type: str
    created_at: datetime
    index_status: Optional[str] = "pending"
    page_count: Optional[int] = None
    index_error: Optional[str] = None

    class Config:
        from_attributes = True
