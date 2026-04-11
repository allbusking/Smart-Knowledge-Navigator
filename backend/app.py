"""
FastAPI-based backend for Corpus Mind Weave
Replaces aiohttp with FastAPI for better structure, validation, and documentation
"""

from __future__ import annotations

import sys
from pathlib import Path
import tempfile
import logging
from typing import Any, List, Optional

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import knowledge store
if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from llm_flan import classify_intent
    from retriever import retrieve
    from synthesizer import generate_answer
else:
    from llm_flan import classify_intent
    from retriever import retrieve
    from synthesizer import generate_answer

try:
    if __package__ is None or __package__ == "":
        from backend.store import STORE, STORE_KIND
    else:
        from .store import STORE, STORE_KIND
    STORE_IMPORT_ERROR = None
except Exception as exc:
    STORE = None
    STORE_KIND = "unavailable"
    STORE_IMPORT_ERROR = exc
    logger.warning(
        "Knowledge store unavailable; continuing with chat-only pipeline support: %s",
        exc,
    )


# ============================================================================
# Pydantic Models for Request/Response Validation
# ============================================================================

class ChunkResponse(BaseModel):
    """Chunk metadata"""
    id: str
    document_id: str
    filename: str
    type: str
    text: str
    page: Optional[int] = None
    section: Optional[str] = None
    relevanceScore: float


class SourceResponse(BaseModel):
    text: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class DocumentResponse(BaseModel):
    """Document metadata"""
    id: str
    filename: str
    type: str
    size: int
    pages: Optional[int] = None
    chunks: int
    status: str
    uploadedAt: str
    summary: str


class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, description="User query")


class ChatResponse(BaseModel):
    intent: str
    answer: str
    sources: List[SourceResponse]


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    documents: int
    store: str


class DocumentsListResponse(BaseModel):
    """Documents list response"""
    documents: List[DocumentResponse]


class UploadResponse(BaseModel):
    """Upload response"""
    documents: List[DocumentResponse]


# ============================================================================
# FastAPI Application Setup
# ============================================================================

app = FastAPI(
    title="Corpus Mind Weave API",
    description="AI-powered document ingestion and retrieval system",
    version="0.1.0",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# Startup & Shutdown Events
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Initialize MongoDB connection on app startup"""
    if STORE is None:
        logger.warning("Skipping store startup because store import failed: %s", STORE_IMPORT_ERROR)
        return

    if STORE_KIND != "mongodb":
        logger.warning("Starting API with %s knowledge store", STORE_KIND)
        return

    try:
        from backend.db import get_mongo_client, init_indexes
        
        logger.info("📊 Initializing MongoDB connection...")
        client = get_mongo_client()
        init_indexes()
        logger.info("✅ MongoDB initialized and ready")
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize MongoDB: {e}")
        # Don't fail app startup - fallback to JSON store will be used


@app.on_event("shutdown")
async def shutdown_event():
    """Close MongoDB connection on app shutdown"""
    try:
        from backend.db import close_mongo_client
        
        logger.info("Closing MongoDB connection...")
        close_mongo_client()
        logger.info("✅ MongoDB connection closed")
        
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")


# ============================================================================
# API Endpoints
# ============================================================================

@app.get("/api/health", response_model=HealthResponse)
async def health():
    """Health check endpoint"""
    return {
        "status": "ok",
        "documents": len(STORE.list_documents()) if STORE is not None else 0,
        "store": STORE_KIND,
    }


@app.get("/api/documents", response_model=DocumentsListResponse)
async def list_documents():
    """List all uploaded documents"""
    if STORE is None:
        raise HTTPException(status_code=503, detail="Knowledge store is unavailable")

    docs = STORE.list_documents()
    return {
        "documents": [
            DocumentResponse(
                id=doc.id,
                filename=doc.filename,
                type=doc.type,
                size=doc.size,
                pages=doc.pages,
                chunks=doc.chunks,
                status=doc.status,
                uploadedAt=doc.uploadedAt,
                summary=doc.summary,
            )
            for doc in docs
        ]
    }


@app.post("/api/documents/upload", response_model=UploadResponse)
async def upload_documents(files: List[UploadFile] = File(...)):
    """
    Upload and ingest documents (PDF, HTML, TXT)
    
    Supports:
    - PDF files (.pdf)
    - HTML files (.html, .htm)
    - Text files (.txt)
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")
    if STORE is None:
        raise HTTPException(status_code=503, detail="Knowledge store is unavailable")

    uploaded = []
    errors = []

    for file in files:
        if not file.filename:
            errors.append("File without name skipped")
            continue

        try:
            # Read file content
            content = await file.read()
            
            # Create temporary file
            suffix = Path(file.filename).suffix or ".bin"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
                temp_file.write(content)
                temp_path = Path(temp_file.name)

            try:
                # Ingest file
                logger.info(f"Processing upload: {file.filename}")
                record = STORE.ingest_file(
                    temp_path,
                    file.filename,
                    file.content_type
                )
                
                uploaded.append(
                    DocumentResponse(
                        id=record.id,
                        filename=record.filename,
                        type=record.type,
                        size=record.size,
                        pages=record.pages,
                        chunks=record.chunks,
                        status=record.status,
                        uploadedAt=record.uploadedAt,
                        summary=record.summary,
                    )
                )
            finally:
                temp_path.unlink(missing_ok=True)

        except Exception as e:
            error_msg = f"Failed to process {file.filename}: {str(e)}"
            logger.error(error_msg)
            errors.append(error_msg)

    if not uploaded:
        raise HTTPException(
            status_code=400,
            detail=f"No files were successfully processed. Errors: {errors}"
        )

    return {"documents": uploaded}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    try:
        intent = classify_intent(query)
        chunks = retrieve(query)
        result = generate_answer(query, chunks, intent)

        return ChatResponse(
            sources=[
                SourceResponse(**source)
                for source in result.get("sources", [])
            ],
            intent=intent,
            answer=result.get("answer", "Not found in documents"),
        )
    except ValueError as e:
        logger.warning(f"Invalid chat request: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error processing chat request: {e}")
        raise HTTPException(status_code=500, detail="Failed to process chat request")


# ============================================================================
# Exception Handlers
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


@app.get("/")
async def root():
    """Root endpoint - API documentation"""
    return {
        "message": "Corpus Mind Weave API",
        "docs": "/docs",
        "openapi": "/openapi.json",
    }


# ============================================================================
# Main
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting Corpus Mind Weave API...")
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        log_level="info",
    )
