from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ...db.session import get_db
from ...schemas.qa import QARequest, QAResponse, Citation, AskDirectRequest
from ...services.chunking import simple_chunk
from ...services.embeddings import get_embedding
from ...services.vectorstore import vector_store
from ...services.text_extraction import extract_text_from_file
from ...services.llm import generate_answer, format_citations
from ...services.gemini_files import ask_with_file
from ...models import Document


router = APIRouter()


@router.post("/index/{document_id}")
def index_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    try:
        text, _ = extract_text_from_file(doc.path, content_type=doc.content_type)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    chunks = simple_chunk(text)
    embd = [(ch, get_embedding(ch)) for ch in chunks]
    ids = vector_store.add(document_id=document_id, chunks=embd)
    return {"indexed_chunks": len(ids)}


@router.post("/ask", response_model=QAResponse)
def ask(payload: QARequest):
    q_emb = get_embedding(payload.question)
    results = vector_store.query(q_emb, top_k=payload.top_k, document_filter=payload.document_ids)
    contexts = [it.text for it, _ in results]
    answer = generate_answer(payload.question, contexts)
    citations_raw = [(it.document_id, it.chunk_id, score, it.text) for it, score in results]
    citations = format_citations(citations_raw)
    return QAResponse(answer=answer, citations=citations)


@router.post("/reset")
def reset_index():
    removed = vector_store.clear()
    return {"cleared": removed}


@router.post("/ask_direct/{document_id}", response_model=QAResponse)
def ask_direct(document_id: int, payload: AskDirectRequest, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    try:
        answer = ask_with_file(document_id=document_id, document_path=doc.path, question=payload.question, content_type=doc.content_type)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    return QAResponse(answer=answer, citations=[])
