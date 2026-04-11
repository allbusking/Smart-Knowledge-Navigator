"""
FastAPI-based backend for Corpus Mind Weave
Replaces aiohttp with FastAPI for better structure, validation, and documentation
"""

from __future__ import annotations

import sys
from pathlib import Path
import tempfile
import logging
from typing import List, Optional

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
    try:
        from backend.knowledge_store_mongo import STORE
        logger.info("✅ Using MongoDB knowledge store")
    except Exception as e:
        logger.warning(f"⚠️  MongoDB not available: {e}. Falling back to JSON store.")
        from backend.knowledge_store import STORE
else:
    try:
        from .knowledge_store_mongo import STORE
        logger.info("✅ Using MongoDB knowledge store")
    except Exception as e:
        logger.warning(f"⚠️  MongoDB not available: {e}. Falling back to JSON store.")
        from .knowledge_store import STORE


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
    """Source citation"""
    id: str
    filename: str
    page: Optional[int] = None
    section: Optional[str] = None
    snippet: str
    relevanceScore: float
    type: str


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


class AgentStep(BaseModel):
    """Agent execution step"""
    agent: str
    status: str
    detail: str
    duration: int


class ChatRequest(BaseModel):
    """Chat request payload"""
    message: str = Field(..., min_length=1, description="User message")
    mode: str = Field(default="summary", description="Answer mode: summary, detailed, etc.")


class ChatResponse(BaseModel):
    """Chat response payload"""
    content: str
    sources: List[SourceResponse]
    confidenceScore: float = 0.0
    coverageInfo: str = ""
    contradictions: List[str] = Field(default_factory=list)
    agentSteps: List[AgentStep] = Field(default_factory=list)
    answerMode: str = "summary"


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    documents: int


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
        "documents": len(STORE.list_documents()),
    }


@app.get("/api/documents", response_model=DocumentsListResponse)
async def list_documents():
    """List all uploaded documents"""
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
    """
    Chat endpoint for querying the knowledge base
    
    Supports:
    - message: User query
    - mode: Answer mode (summary, detailed, etc.)
    """
    message = request.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    try:
        result = STORE.answer(message, request.mode)
        
        # Convert to response model
        return ChatResponse(
            content=result.get("content", ""),
            sources=[
                SourceResponse(**source) 
                for source in result.get("sources", [])
            ],
            confidenceScore=result.get("confidenceScore", 0.0),
            coverageInfo=result.get("coverageInfo", ""),
            contradictions=result.get("contradictions", []),
            agentSteps=[
                AgentStep(**step)
                for step in result.get("agentSteps", [])
            ],
            answerMode=result.get("answerMode", "summary"),
        )
    except Exception as e:
        logger.error(f"Error processing chat request: {e}")
        raise HTTPException(status_code=500, detail=str(e))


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
