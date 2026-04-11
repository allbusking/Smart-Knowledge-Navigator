#!/usr/bin/env python
"""Test MongoDB CRUD operations with knowledge_store_mongo"""

from backend.db import get_database, close_mongo_client
from backend.knowledge_store_mongo import STORE
import json
import tempfile
import os

print("Testing MongoDB CRUD Operations\n")

# Test 1: Insert a test document
print("Test 1: Creating a test document...")
try:
    # Create a temporary test file (Windows-compatible)
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write("This is a test document for MongoDB integration.\n")
        f.write("It contains some sample text for testing.")
        test_file = f.name
    
    # Ingest the file
    from pathlib import Path
    doc_record = STORE.ingest_file(Path(test_file), "test_document.txt", "text/plain")
    print(f"✓ Document created: {doc_record.id}")
    print(f"  Filename: {doc_record.filename}")
    print(f"  Chunks: {doc_record.chunks}")
    print(f"  Status: {doc_record.status}\n")
    
except Exception as e:
    print(f"✗ Failed to create document: {e}\n")
    raise

# Test 2: List documents
print("Test 2: Listing all documents...")
try:
    docs = STORE.list_documents()
    print(f"✓ Found {len(docs)} document(s)")
    for doc in docs:
        print(f"  - {doc.filename}: {doc.chunks} chunks\n")
        
except Exception as e:
    print(f"✗ Failed to list documents: {e}\n")
    raise

# Test 3: Query/Search
print("Test 3: Searching documents...")
try:
    query = "test document"
    results = STORE.search(query)
    print(f"✓ Search returned {len(results)} result(s) for '{query}'")
    for i, result in enumerate(results[:3], 1):
        print(f"  {i}. Score: {result['relevanceScore']:.2f}")
        print(f"     Text: {result['text'][:100]}...\n")
        
except Exception as e:
    print(f"✗ Failed to search: {e}\n")
    raise

# Test 4: Direct database inspection
print("Test 4: Database inspection...")
try:
    db = get_database()
    
    # Check collections
    collections = db.list_collection_names()
    print(f"✓ Collections: {collections}")
    
    # Check document count
    doc_count = db.documents.count_documents({})
    chunk_count = db.chunks.count_documents({})
    print(f"✓ Documents in DB: {doc_count}")
    print(f"✓ Chunks in DB: {chunk_count}\n")
    
except Exception as e:
    print(f"✗ Failed to inspect database: {e}\n")
    raise

# Test 5: Clean up test document
print("Test 5: Cleaning up test document...")
try:
    # Delete the test document from DB
    db = get_database()
    db.documents.delete_one({"filename": "test_document.txt"})
    db.chunks.delete_many({"filename": "test_document.txt"})
    print("✓ Test document removed from database\n")
    
except Exception as e:
    print(f"✗ Failed to clean up: {e}\n")
    raise

print("=" * 50)
print("✅ All MongoDB CRUD tests passed!")
print("=" * 50)

# Cleanup
try:
    if os.path.exists(test_file):
        os.unlink(test_file)
except:
    pass

close_mongo_client()
