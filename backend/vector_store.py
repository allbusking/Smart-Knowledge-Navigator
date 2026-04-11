"""
Vector Store Module
Handles vector storage and similarity search using FAISS
"""

import logging
import numpy as np
from typing import List, Dict, Tuple, Optional
import faiss

from backend.embeddings import generate_embeddings, EMBEDDING_DIMENSION

logger = logging.getLogger(__name__)

# In-memory FAISS index (shared across app)
_vector_index: Optional[faiss.IndexFlatL2] = None
_index_id_map: List[str] = []  # Maps FAISS row index to chunk ID


def get_vector_index() -> Tuple[faiss.IndexFlatL2, List[str]]:
    """Get or create FAISS vector index"""
    global _vector_index, _index_id_map
    
    if _vector_index is None:
        logger.info(f"Initializing FAISS index with dimension {EMBEDDING_DIMENSION}...")
        _vector_index = faiss.IndexFlatL2(EMBEDDING_DIMENSION)
        _index_id_map = []
        logger.info("✅ FAISS index initialized")
    
    return _vector_index, _index_id_map


def add_vectors(chunk_ids: List[str], embeddings: np.ndarray) -> None:
    """
    Add vectors to the FAISS index
    
    Args:
        chunk_ids: List of chunk IDs corresponding to embeddings
        embeddings: numpy array of shape (n, EMBEDDING_DIMENSION)
    """
    if len(chunk_ids) == 0 or embeddings.shape[0] == 0:
        return
    
    if len(chunk_ids) != embeddings.shape[0]:
        raise ValueError("Mismatch between number of IDs and embeddings")
    
    index, id_map = get_vector_index()
    
    # Ensure embeddings are contiguous float32
    embeddings = np.ascontiguousarray(embeddings, dtype=np.float32)
    
    # Add to index
    index.add(embeddings)
    id_map.extend(chunk_ids)
    
    logger.info(f"Added {len(chunk_ids)} vectors to index. Total: {len(id_map)}")


def search_vectors(query_text: str, top_k: int = 5) -> List[Tuple[str, float]]:
    """
    Search for similar vectors using FAISS
    
    Args:
        query_text: Query text to embed and search
        top_k: Number of results to return
        
    Returns:
        List of (chunk_id, distance) tuples sorted by distance (lower is better)
    """
    index, id_map = get_vector_index()
    
    if len(id_map) == 0:
        logger.warning("Vector index is empty")
        return []
    
    # Generate embedding for query
    query_embedding = generate_embeddings([query_text])
    query_embedding = np.ascontiguousarray(query_embedding, dtype=np.float32)
    
    # Search
    distances, indices = index.search(query_embedding, min(top_k, len(id_map)))
    
    # Convert distances to similarities (L2 distance -> similarity)
    # Higher similarity = lower L2 distance
    results = []
    for idx, distance in zip(indices[0], distances[0]):
        if idx >= 0:  # -1 means no result
            chunk_id = id_map[idx]
            # Convert L2 distance to similarity score (0-1)
            # Using 1/(1+distance) to get similarity in [0,1]
            similarity = 1.0 / (1.0 + float(distance))
            results.append((chunk_id, similarity))
    
    return results


def rebuild_index_from_embeddings(embeddings_data: List[Dict]) -> None:
    """
    Rebuild FAISS index from MongoDB embeddings
    
    Args:
        embeddings_data: List of dicts with 'chunk_id' and 'embedding' keys
    """
    global _vector_index, _index_id_map
    
    # Reset index
    _vector_index = None
    _index_id_map = []
    
    if not embeddings_data:
        logger.info("No embeddings to rebuild index from")
        return
    
    # Extract chunk IDs and embeddings
    chunk_ids = []
    embeddings = []
    
    for data in embeddings_data:
        chunk_id = data.get("chunk_id") or data.get("id")
        embedding = data.get("embedding")
        if not chunk_id or embedding is None:
            continue

        chunk_ids.append(chunk_id)
        embeddings.append(embedding)

    if not chunk_ids:
        logger.info("No valid embeddings found to rebuild index from")
        return

    embeddings_array = np.array(embeddings, dtype=np.float32)
    
    # Add to fresh index
    add_vectors(chunk_ids, embeddings_array)
    
    logger.info(f"Rebuilt FAISS index with {len(chunk_ids)} embeddings")


def clear_index() -> None:
    """Clear the vector index"""
    global _vector_index, _index_id_map
    
    _vector_index = None
    _index_id_map = []
    logger.info("✅ Vector index cleared")
