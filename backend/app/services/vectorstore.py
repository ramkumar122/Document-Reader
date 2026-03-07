from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple
import math


def cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


@dataclass
class StoredChunk:
    chunk_id: int
    document_id: int
    text: str
    embedding: list[float]


class InMemoryVectorStore:
    def __init__(self) -> None:
        self._store: list[StoredChunk] = []
        self._counter = 1

    def add(
        self,
        document_id: int,
        chunks: list[tuple[str, list[float]]],
    ) -> list[int]:
        ids = []
        for text, emb in chunks:
            cid = self._counter
            self._counter += 1
            self._store.append(
                StoredChunk(
                    chunk_id=cid,
                    document_id=document_id,
                    text=text,
                    embedding=emb,
                ),
            )
            ids.append(cid)
        return ids

    def query(
        self,
        query_emb: list[float],
        top_k: int = 4,
        document_filter: list[int] | None = None,
    ) -> List[Tuple[StoredChunk, float]]:
        scored: list[tuple[StoredChunk, float]] = []
        for item in self._store:
            if document_filter and item.document_id not in document_filter:
                continue
            score = cosine_similarity(query_emb, item.embedding)
            scored.append((item, score))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]

    def clear(self) -> int:
        n = len(self._store)
        self._store.clear()
        self._counter = 1
        return n


# Singleton for app lifetime
vector_store = InMemoryVectorStore()
