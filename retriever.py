"""Retrieval helpers backed by the shared FAISS and knowledge-store pipeline."""

from __future__ import annotations

from typing import Any, List

import faiss
import numpy as np

from backend.embeddings import generate_embedding
from backend.vector_store import search_vectors


EMBEDDING_DIMENSION = 384

_index = faiss.IndexFlatL2(EMBEDDING_DIMENSION)
_chunk_map: List[dict[str, Any]] = []


def add_embeddings(embeddings: list, chunks: list) -> None:
    """
    Add chunk embeddings to the in-memory FAISS index.

    Args:
        embeddings: Sequence of embedding vectors.
        chunks: Sequence of chunk dicts aligned with the embeddings.
    """
    if len(embeddings) != len(chunks):
        raise ValueError("embeddings and chunks must have the same length")

    if not embeddings:
        return

    embedding_array = np.asarray(embeddings, dtype=np.float32)
    if embedding_array.ndim != 2 or embedding_array.shape[1] != EMBEDDING_DIMENSION:
        raise ValueError(f"embeddings must have shape (n, {EMBEDDING_DIMENSION})")

    _index.add(embedding_array)
    _chunk_map.extend(chunks)


def search(query_embedding, k: int = 5) -> list:
    """
    Search the in-memory FAISS index and return the top-k chunks.

    Args:
        query_embedding: Single embedding vector for the query.
        k: Maximum number of chunks to return.

    Returns:
        List of top-k chunk objects.
    """
    if _index.ntotal == 0:
        return []

    query_array = np.asarray(query_embedding, dtype=np.float32)
    if query_array.ndim == 1:
        query_array = np.expand_dims(query_array, axis=0)

    if query_array.shape[1] != EMBEDDING_DIMENSION:
        raise ValueError(f"query_embedding must have dimension {EMBEDDING_DIMENSION}")

    _, indices = _index.search(query_array, min(k, _index.ntotal))
    return [_chunk_map[idx] for idx in indices[0] if idx >= 0]


def retrieve(query: str, k: int = 5) -> list[dict[str, Any]]:
    """
    Embed the query, search the FAISS index, and return top-k chunks.

    Each returned chunk has the shape:
    {
        "text": str,
        "metadata": dict,
    }
    """
    if not query.strip():
        raise ValueError("query cannot be empty")
    if k <= 0:
        return []

    try:
        from backend.store import STORE, STORE_KIND
    except Exception:
        STORE = None
        STORE_KIND = ""

    if STORE is not None and STORE_KIND == "mongodb":
        vector_matches = search_vectors(query, top_k=k)
        if not vector_matches:
            return []

        chunk_ids = [chunk_id for chunk_id, _ in vector_matches]
        chunks = list(STORE.db.chunks.find({"id": {"$in": chunk_ids}}, {"_id": 0}))
        chunk_by_id = {chunk["id"]: chunk for chunk in chunks}

        results: list[dict[str, Any]] = []
        for chunk_id in chunk_ids:
            chunk = chunk_by_id.get(chunk_id)
            if not chunk:
                continue
            results.append(
                {
                    "text": str(chunk.get("text", "")),
                    "metadata": {
                        key: value
                        for key, value in chunk.items()
                        if key not in {"_id", "embedding", "text"}
                    },
                }
            )
        return results[:k]

    if STORE is not None and hasattr(STORE, "search"):
        matches = STORE.search(query, limit=k)
        return [
            {
                "text": getattr(chunk, "text", ""),
                "metadata": {
                    "id": getattr(chunk, "id", None),
                    "document_id": getattr(chunk, "document_id", None),
                    "filename": getattr(chunk, "filename", None),
                    "type": getattr(chunk, "type", None),
                    "page": getattr(chunk, "page", None),
                    "section": getattr(chunk, "section", None),
                    "relevanceScore": getattr(chunk, "relevanceScore", None),
                },
            }
            for chunk in matches
        ]

    query_embedding = generate_embedding(query)
    matches = search(query_embedding, k=k)

    results: list[dict[str, Any]] = []
    for chunk in matches:
        text = str(chunk.get("text", ""))
        metadata = dict(chunk.get("metadata", {}))

        if not metadata:
            metadata = {
                key: value
                for key, value in chunk.items()
                if key != "text"
            }

        results.append(
            {
                "text": text,
                "metadata": metadata,
            }
        )

    return results
