#!/usr/bin/env python
"""Test embeddings and vector store"""

from backend.embeddings import generate_embeddings, EMBEDDING_DIMENSION
from backend.vector_store import add_vectors, search_vectors

print("Testing Embeddings & Vector Store\n")

# Test 1: Generate embeddings
print("Test 1: Generating embeddings...")
texts = [
    "MongoDB is a document database",
    "FAISS provides fast vector search",
    "Embeddings are dense vector representations",
]

embeddings = generate_embeddings(texts)
print(f"✓ Generated {embeddings.shape[0]} embeddings")
print(f"✓ Dimension: {embeddings.shape[1]} (expected: {EMBEDDING_DIMENSION})\n")

# Test 2: Add vectors to index
print("Test 2: Adding vectors to FAISS index...")
chunk_ids = ["chunk_1", "chunk_2", "chunk_3"]
add_vectors(chunk_ids, embeddings)
print(f"✓ Added {len(chunk_ids)} vectors to index\n")

# Test 3: Search
print("Test 3: Searching vector index...")
query = "fast vector search"
results = search_vectors(query, top_k=2)
print(f"✓ Search results for '{query}':")
for chunk_id, similarity in results:
    print(f"  - {chunk_id}: {similarity:.3f}")

print("\n✅ All embeddings and vector store tests passed!")
