"""
MongoDB Connection Module
Handles connections to both local MongoDB and MongoDB Atlas
"""

import os
import logging
from typing import Optional
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# ============================================================================
# MongoDB Configuration
# ============================================================================

MONGODB_URI = os.getenv(
    "MONGODB_URI",
    "mongodb://localhost:27017"  # Default to local MongoDB
)

DATABASE_NAME = os.getenv("DATABASE_NAME", "corpus_mind_weave")

# Connection pool configuration for development/MVP (traditional server pattern)
# Rationale: Limited concurrent requests in development, but need quick response times
MONGODB_CONFIG = {
    "serverSelectionTimeoutMS": 5000,      # Fail fast if server unavailable
    "connectTimeoutMS": 10000,              # 10 seconds to establish connection
    "socketTimeoutMS": 30000,               # 30 second timeout for socket operations
    "maxPoolSize": 20,                      # Max connections in pool (development)
    "minPoolSize": 5,                       # Min pre-warmed connections
    "maxIdleTimeMS": 600000,                # 10 minutes max idle time
    "retryWrites": True,                    # Automatic retry on transient errors
}

# ============================================================================
# MongoDB Client & Connection (Singleton Pattern)
# ============================================================================

_mongo_client: Optional[MongoClient] = None


def get_mongo_client() -> MongoClient:
    """
    Get or create MongoDB client using singleton pattern.
    Reuses the same client instance across the application to avoid
    creating multiple connection pools and wasting resources.
    """
    global _mongo_client
    
    if _mongo_client is not None:
        return _mongo_client
    
    try:
        logger.info(f"Creating MongoDB client for {MONGODB_URI}...")
        _mongo_client = MongoClient(MONGODB_URI, **MONGODB_CONFIG)
        
        # Verify connection
        _mongo_client.admin.command("ping")
        logger.info("✅ MongoDB connection successful")
        logger.info(f"   Pool: min={MONGODB_CONFIG['minPoolSize']}, max={MONGODB_CONFIG['maxPoolSize']}")
        
        return _mongo_client
    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        logger.error(f"❌ MongoDB connection failed: {e}")
        _mongo_client = None
        raise


def get_database():
    """Get MongoDB database instance using the singleton client"""
    client = get_mongo_client()
    return client[DATABASE_NAME]


def init_indexes():
    """Initialize MongoDB indexes for better performance"""
    db = get_database()
    
    # Documents collection indexes
    db.documents.create_index("id", unique=True)
    db.documents.create_index("uploadedAt")
    db.documents.create_index("status")
    
    # Chunks collection indexes
    db.chunks.create_index("id", unique=True)
    db.chunks.create_index("document_id")
    db.chunks.create_index("text")  # For keyword search
    
    logger.info("✅ MongoDB indexes created")


def close_mongo_client():
    """Close MongoDB client and cleanup resources"""
    global _mongo_client
    if _mongo_client is not None:
        try:
            _mongo_client.close()
            logger.info("✅ MongoDB client closed")
        except Exception as e:
            logger.error(f"Error closing MongoDB client: {e}")
        finally:
            _mongo_client = None


# ============================================================================
# Connection Test
# ============================================================================

if __name__ == "__main__":
    try:
        client = get_mongo_client()
        db = get_database()
        
        print(f"✅ Connected to MongoDB: {DATABASE_NAME}")
        print(f"   URI: {MONGODB_URI}")
        print(f"   Collections: {db.list_collection_names()}")
        
        init_indexes()
    except Exception as e:
        print(f"❌ Connection failed: {e}")
