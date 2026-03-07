import os
from typing import List

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends,
    HTTPException,
    BackgroundTasks,
)
from sqlalchemy.orm import Session

from ...core.config import settings
from ...db.session import get_db
from ...models import Document
from ...schemas.documents import DocumentOut
from ...services.indexing import run_indexing


router = APIRouter()


@router.post("/upload", response_model=DocumentOut)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    os.makedirs(settings.upload_dir, exist_ok=True)
    base = os.path.basename(file.filename or "unnamed")
    dest_path = os.path.join(settings.upload_dir, base)
    with open(dest_path, "wb") as f:
        content = await file.read()
        f.write(content)

    doc = Document(
        filename=file.filename or "unnamed",
        content_type=file.content_type or "application/octet-stream",
        path=dest_path,
        index_status="pending",
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    # Index in background so 100k+ page docs don't block the request
    background_tasks.add_task(run_indexing, doc.id)
    return doc


@router.get("/", response_model=List[DocumentOut])
def list_documents(db: Session = Depends(get_db)):
    docs = db.query(Document).order_by(Document.created_at.desc()).all()
    return docs


@router.get("/{document_id}", response_model=DocumentOut)
def get_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@router.delete("/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    try:
        if os.path.exists(doc.path):
            os.remove(doc.path)
    except Exception:
        pass
    db.delete(doc)
    db.commit()
    return {"status": "deleted"}
