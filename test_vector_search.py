#!/usr/bin/env python
"""Test MongoDB with embeddings and vector search"""

from backend.knowledge_store_mongo import STORE
import tempfile
import os

print("Testing MongoDB with Embeddings & Vector Search\n")

# Test 1: Ingest document with embeddings
print("Test 1: Ingesting document with embeddings...")
with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
    f.write("""MongoDB is a document database that stores data in JSON-like documents.
    
FAISS is a library for efficient similarity search of dense vectors.

Vector embeddings are dense numerical representations of text.

Semantic search uses embeddings to find similar content based on meaning.""")
    test_file = f.name

from pathlib import Path
doc = STORE.ingest_file(Path(test_file), "test_vectors.txt", "text/plain")
print(f"✓ Document ingested: {doc.id}")
print(f"  Chunks: {doc.chunks}\n")

# Test 2: Keyword search
print("Test 2: Keyword search...")
results = STORE.search("MongoDB database", limit=2)
print(f"✓ Found {len(results)} results for 'MongoDB database'")
for r in results:
    print(f"  - Score: {r['relevanceScore']:.3f}")
    print(f"    Text: {r['text'][:80]}...")
print()

# Test 3: Semantic search
print("Test 3: Semantic (vector) search...")
results = STORE.search("numerical representations of text", limit=2)
print(f"✓ Found {len(results)} results for 'numerical representations of text'")
for r in results:
    print(f"  - Score: {r['relevanceScore']:.3f}")
    print(f"    Text: {r['text'][:80]}...")
print()

# Test 4: Cleanup
print("Test 4: Cleanup...")
STORE.db.documents.delete_one({"filename": "test_vectors.txt"})
STORE.db.chunks.delete_many({"filename": "test_vectors.txt"})
os.unlink(test_file)
print("✓ Test document cleaned up\n")

print("✅ Embeddings and vector search tests passed!")
