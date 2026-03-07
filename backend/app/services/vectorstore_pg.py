"""
PgVector-backed vector store for scalable similarity search (100k+ pages).
Uses the chunks table with embedding_vector column and pgvector extension.
"""
from __future__ import annotations

from typing import List, Tuple

from sqlalchemy import text, delete
from sqlalchemy.orm import Session

from ..models import Chunk
from ..db.session import SessionLocal


def _ensure_extension(db: Session) -> None:
    db.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    db.commit()


def add_chunks(
    document_id: int,
    chunks: List[Tuple[str, str, List[float]]],
    db: Session | None = None,
) -> List[int]:
    """
    chunks: [(text, page_range, embedding), ...]
    Returns list of chunk ids.
    """
    own_session = db is None
    if own_session:
        db = SessionLocal()
    try:
        _ensure_extension(db)
        ids = []
        for text_val, page_range, embedding in chunks:
            c = Chunk(
                document_id=document_id,
                text=text_val,
                page_range=page_range,
                embedding_vector=embedding,
            )
            db.add(c)
            db.flush()
            ids.append(c.id)
        if own_session:
            db.commit()
        return ids
    finally:
        if own_session:
            db.close()


def delete_chunks_for_document(document_id: int, db: Session | None = None) -> int:
    """Remove all chunks for a document. Returns count deleted."""
    own_session = db is None
    if own_session:
        db = SessionLocal()
    try:
        result = db.execute(delete(Chunk).where(Chunk.document_id == document_id))
        if own_session:
            db.commit()
        return result.rowcount
    finally:
        if own_session:
            db.close()


def query_similar(
    query_embedding: List[float],
    top_k: int = 10,
    document_ids: List[int] | None = None,
    db: Session | None = None,
) -> List[Tuple[Chunk, float]]:
    """
    Cosine similarity search. Returns [(Chunk, score), ...], score in [0, 1].
    pgvector: cosine_distance = 1 - cosine_sim; we order by distance ASC.
    """
    import json

    own_session = db is None
    if own_session:
        db = SessionLocal()
    try:
        vec_str = json.dumps([float(x) for x in query_embedding])
        doc_filter = ""
        if document_ids:
            ids_str = ",".join(str(i) for i in document_ids)
            doc_filter = f"AND document_id IN ({ids_str})"
        # 1 - cosine_distance = similarity
        sql = text(f"""
            SELECT id, document_id, page_range, text,
                   1 - (embedding_vector <=> :vec::vector) AS score
            FROM chunks
            WHERE embedding_vector IS NOT NULL {doc_filter}
            ORDER BY embedding_vector <=> :vec::vector
            LIMIT :top_k
        """)
        rows = db.execute(
            sql,
            {"vec": vec_str, "top_k": top_k},
        ).fetchall()
        chunk_ids = [r[0] for r in rows]
        chunks_by_id = {
            c.id: c
            for c in db.query(Chunk).filter(Chunk.id.in_(chunk_ids)).all()
        }
        result = []
        for row in rows:
            cid, doc_id, page_range, text_val, score = row
            chunk = chunks_by_id.get(cid)
            if chunk:
                result.append((chunk, float(score)))
        return result
    finally:
        if own_session:
            db.close()
