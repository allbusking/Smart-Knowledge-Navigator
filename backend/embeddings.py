"""
Embeddings Module
Handles generating embeddings using sentence-transformers
"""

import logging
import numpy as np
from typing import List, Optional
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)

# Cache for embeddings model (loaded once)
_embedding_model: Optional[SentenceTransformer] = None

# Model configuration
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"  # Fast, lightweight, good quality for MVP
EMBEDDING_DIMENSION = 384  # Output dimension for all-MiniLM-L6-v2


def get_embedding_model() -> SentenceTransformer:
    """Get or load embedding model (singleton pattern)"""
    global _embedding_model
    
    if _embedding_model is None:
        logger.info(f"Loading embedding model: {EMBEDDING_MODEL_NAME}...")
        try:
            _embedding_model = SentenceTransformer(EMBEDDING_MODEL_NAME)
            logger.info(f"✅ Embedding model loaded. Dimension: {EMBEDDING_DIMENSION}")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise
    
    return _embedding_model


def generate_embeddings(texts: List[str]) -> np.ndarray:
    """
    Generate embeddings for a list of texts
    
    Args:
        texts: List of text strings to embed
        
    Returns:
        numpy array of shape (len(texts), EMBEDDING_DIMENSION)
    """
    if not texts:
        return np.array([]).reshape(0, EMBEDDING_DIMENSION)
    
    model = get_embedding_model()
    
    try:
        embeddings = model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
        return embeddings
    except Exception as e:
        logger.error(f"Error generating embeddings: {e}")
        raise


def generate_embedding(text: str) -> np.ndarray:
    """
    Generate embedding for a single text
    
    Args:
        text: Text string to embed
        
    Returns:
        numpy array of shape (EMBEDDING_DIMENSION,)
    """
    embeddings = generate_embeddings([text])
    return embeddings[0]


def cosine_similarity(embedding1: np.ndarray, embedding2: np.ndarray) -> float:
    """
    Calculate cosine similarity between two embeddings
    
    Args:
        embedding1: First embedding vector
        embedding2: Second embedding vector
        
    Returns:
        Cosine similarity score (0-1)
    """
    # Normalize vectors
    norm1 = np.linalg.norm(embedding1)
    norm2 = np.linalg.norm(embedding2)
    
    if norm1 == 0 or norm2 == 0:
        return 0.0
    
    # Calculate cosine similarity
    similarity = np.dot(embedding1, embedding2) / (norm1 * norm2)
    return float(similarity)
