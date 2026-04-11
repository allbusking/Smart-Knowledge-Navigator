#!/usr/bin/env python
"""Test MongoDB connection"""

from backend.db import get_mongo_client, get_database, init_indexes

print("Testing MongoDB connection...")
try:
    client = get_mongo_client()
    db = get_database()
    print(f"✓ Connected to MongoDB")
    print(f"✓ Database: {db.name}")
    collections = db.list_collection_names()
    print(f"✓ Collections: {collections if collections else 'None yet'}")
    
    # Initialize indexes
    print("\nInitializing indexes...")
    init_indexes()
    print("✓ Indexes initialized")
    
    # Check if indexes were created
    documents_indexes = db['documents'].list_indexes()
    print(f"✓ Documents collection indexes: {list(documents_indexes)}")
    
except Exception as e:
    print(f"❌ Error: {e}")
    raise
