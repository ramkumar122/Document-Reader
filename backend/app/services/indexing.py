"""
Background indexing: extract text (page-aware), chunk, embed in batches, store in pgvector.
Designed to scale to 100k+ pages (batch embed, batch insert, status updates).
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from ..db.session import SessionLocal
from ..models import Document
from .text_extraction import extract_text_by_page
from .chunking import page_aware_chunk
from .embeddings import get_embeddings_batch
from .vectorstore_pg import add_chunks, delete_chunks_for_document

BATCH_EMBED_SIZE = 50
BATCH_INSERT_SIZE = 100


def run_indexing(document_id: int) -> None:
    """
    Synchronous indexing: extract -> chunk -> embed in batches -> persist.
    Updates Document.index_status and page_count. Call from BackgroundTasks or worker.
    """
    db = SessionLocal()
    try:
        doc = db.query(Document).filter(Document.id == document_id).first()
        if not doc:
            return
        doc.index_status = "indexing"
        doc.index_error = None
        db.commit()

        try:
            pages, total_pages = extract_text_by_page(doc.path, doc.content_type)
            if total_pages is not None:
                doc.page_count = total_pages
                db.commit()

            chunk_tuples = page_aware_chunk(pages, max_tokens=512, overlap=50)
            if not chunk_tuples:
                doc.index_status = "done"
                doc.index_error = None
                db.commit()
                return

            # Delete existing chunks for re-index
            delete_chunks_for_document(document_id, db=db)

            texts = [t for t, _ in chunk_tuples]
            all_embeddings = get_embeddings_batch(texts, batch_size=BATCH_EMBED_SIZE)

            # Build (text, page_range, embedding) and insert in batches
            data = [
                (text, page_range, emb)
                for (text, page_range), emb in zip(chunk_tuples, all_embeddings)
            ]
            for i in range(0, len(data), BATCH_INSERT_SIZE):
                batch = data[i : i + BATCH_INSERT_SIZE]
                add_chunks(document_id, batch, db=db)

            doc.index_status = "done"
            doc.index_error = None
            db.commit()
        except Exception as e:
            doc.index_status = "failed"
            doc.index_error = str(e)
            db.commit()
            raise
    finally:
        db.close()
