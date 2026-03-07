from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

from ...db.session import get_db
from ...schemas.qa import QARequest, QAResponse, Citation, AskDirectRequest
from ...services.chunking import simple_chunk
from ...services.embeddings import get_embedding
from ...services.vectorstore import vector_store
from ...services.vectorstore_pg import query_similar
from ...services.text_extraction import extract_text_from_file
from ...services.llm import generate_answer, format_citations
from ...services.gemini_files import ask_with_file
from ...models import Document


router = APIRouter()


@router.post("/index/{document_id}")
def index_document(document_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Trigger (re-)indexing in background. Uses pgvector for persistence and scale."""
    from ...services.indexing import run_indexing
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    background_tasks.add_task(run_indexing, document_id)
    return {"status": "indexing", "message": "Indexing started in background. Poll GET /api/v1/documents/{id} for index_status."}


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
    """
    Ask about a document: uses RAG (pgvector) when document is indexed (scales to 100k+ pages),
    otherwise falls back to direct Gemini/file for small or not-yet-indexed docs.
    """
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    try:
        if doc.index_status == "done":
            q_emb = get_embedding(payload.question)
            results = query_similar(q_emb, top_k=8, document_ids=[document_id])
            if results:
                contexts = [c.text for c, _ in results]
                answer = generate_answer(payload.question, contexts)
                citations = [
                    Citation(
                        document_id=c.document_id,
                        chunk_id=c.id,
                        score=score,
                        snippet=(c.text[:200] + "..." if len(c.text) > 200 else c.text),
                        page_range=c.page_range,
                    )
                    for c, score in results
                ]
                return QAResponse(answer=answer, citations=citations)
        answer = ask_with_file(
            document_id=document_id,
            document_path=doc.path,
            question=payload.question,
            content_type=doc.content_type,
        )
        return QAResponse(answer=answer, citations=[])
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
