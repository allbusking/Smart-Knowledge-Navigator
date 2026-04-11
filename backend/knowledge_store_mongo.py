"""
MongoDB-backed Knowledge Store
Replaces JSON file storage with MongoDB for persistence and scalability
"""

from __future__ import annotations

import sys
from pathlib import Path
import tempfile
import time
import logging
import uuid
import re
import numpy as np
from typing import Any, Dict, Iterable, List, Optional
from datetime import datetime

# Import MongoDB connection
if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from backend.db import get_database, init_indexes
    from backend.embeddings import generate_embeddings
    from backend.vector_store import add_vectors, rebuild_index_from_embeddings, search_vectors
    from backend.knowledge_store import (
        _HTMLTextExtractor,
        _slugify_filename,
        _normalize_type,
        _load_text_file,
        _extract_html_text,
        _extract_pdf_pages,
        _chunk_text,
        _score_chunk,
        _make_snippet,
        _build_answer_prompt,
        ParsedDocument,
        ChunkRecord,
        DocumentRecord,
    )
    from services.llm import generate_text
else:
    from .db import get_database, init_indexes
    from .embeddings import generate_embeddings
    from .vector_store import add_vectors, rebuild_index_from_embeddings, search_vectors
    from .knowledge_store import (
        _HTMLTextExtractor,
        _slugify_filename,
        _normalize_type,
        _load_text_file,
        _extract_html_text,
        _extract_pdf_pages,
        _chunk_text,
        _score_chunk,
        _make_snippet,
        _build_answer_prompt,
        ParsedDocument,
        ChunkRecord,
        DocumentRecord,
    )
    from services.llm import generate_text

logger = logging.getLogger(__name__)

# ============================================================================
# MongoDB Knowledge Store
# ============================================================================

class MongoKnowledgeStore:
    """MongoDB-backed knowledge store with lazy embeddings loading"""
    
    _embeddings_loaded = False
    
    def __init__(self):
        """Initialize MongoDB connection and indexes (embeddings loaded on first use)"""
        try:
            self.db = get_database()
            init_indexes()
            logger.info("✅ MongoDB initialized and indexes created")
        except Exception as e:
            logger.error(f"❌ Failed to initialize MongoDB: {e}")
            raise
    
    def _ensure_embeddings_loaded(self) -> None:
        """Lazy load embeddings into FAISS on first search/ingest (not on import)"""
        if MongoKnowledgeStore._embeddings_loaded:
            return
        
        try:
            logger.info("Loading embeddings into FAISS vector index...")
            self._load_embeddings_to_faiss()
            MongoKnowledgeStore._embeddings_loaded = True
        except Exception as e:
            logger.warning(f"Could not load embeddings to FAISS: {e}")
            MongoKnowledgeStore._embeddings_loaded = True  # Don't retry
    
    def _load_embeddings_to_faiss(self) -> None:
        """Load existing embeddings from MongoDB into FAISS index"""
        try:
            chunks = list(self.db.chunks.find({"embedding": {"$exists": True}}, {"_id": 0}))
            if chunks:
                chunk_ids = [c["id"] for c in chunks]
                embeddings = np.array([c["embedding"] for c in chunks], dtype=np.float32)
                add_vectors(chunk_ids, embeddings)
                logger.info(f"✅ Loaded {len(chunk_ids)} embeddings to FAISS")
        except Exception as e:
            logger.warning(f"Could not load embeddings to FAISS: {e}")
    
    def list_documents(self) -> List[DocumentRecord]:
        """List all uploaded documents from MongoDB"""
        try:
            docs = list(self.db.documents.find({}, {"_id": 0}))
            return [DocumentRecord(**doc) for doc in docs]
        except Exception as e:
            logger.error(f"Error listing documents: {e}")
            return []
    
    def ingest_file(self, source_path: Path, filename: str, content_type: Optional[str] = None) -> DocumentRecord:
        """Ingest file into MongoDB"""
        # Ensure embeddings are loaded before ingesting
        self._ensure_embeddings_loaded()
        
        start_time = time.time()
        logger.info(f"🔄 Starting ingest of {filename}...")
        
        file_type = _normalize_type(filename, content_type)
        document_id = uuid.uuid4().hex[:10]
        uploaded_at = datetime.utcnow().isoformat() + "Z"
        stored_name = f"{document_id}_{_slugify_filename(filename)}"
        stored_path = Path(__file__).parent / "data" / "uploads" / stored_name
        
        # Ensure directory exists
        stored_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Copy file
        copy_start = time.time()
        stored_path.write_bytes(source_path.read_bytes())
        copy_time = time.time() - copy_start
        logger.info(f"  ✓ File copied in {copy_time:.2f}s")

        documents: List[tuple[ParsedDocument, Optional[int]]] = []
        pages: Optional[int] = None
        
        # Parse file based on type
        if file_type == "pdf":
            parse_start = time.time()
            try:
                page_texts = _extract_pdf_pages(stored_path)
                documents = [
                    (ParsedDocument(text=page_text), index + 1)
                    for index, page_text in enumerate(page_texts)
                    if page_text.strip()
                ]
                pages = len(page_texts)
                parse_time = time.time() - parse_start
                logger.info(f"  ✓ PDF parsed ({len(page_texts)} pages) in {parse_time:.2f}s")
            except Exception as e:
                logger.warning(f"  ⚠ PDF parsing failed: {e}. Trying as text...")
                try:
                    documents = [(ParsedDocument(text=_extract_html_text(stored_path)), None)]
                except Exception:
                    documents = [(ParsedDocument(text=_load_text_file(stored_path)), None)]
                pages = None
        elif file_type == "html":
            parse_start = time.time()
            try:
                documents = [(ParsedDocument(text=_extract_html_text(stored_path)), None)]
                parse_time = time.time() - parse_start
                logger.info(f"  ✓ HTML parsed in {parse_time:.2f}s")
            except Exception:
                logger.warning(f"  ⚠ HTML parsing failed. Trying as plain text...")
                documents = [(ParsedDocument(text=_load_text_file(stored_path)), None)]
            pages = None
        elif file_type in {"txt", "text"}:
            documents = [(ParsedDocument(text=_load_text_file(stored_path)), None)]
            pages = None
        else:
            try:
                documents = [(ParsedDocument(text=_load_text_file(stored_path)), None)]
                pages = None
            except Exception as e:
                raise ValueError(f"Could not parse file {filename}: {e}")

        # Chunk text
        chunks: List[Dict[str, Any]] = []
        chunk_start = time.time()
        for node, page_number in documents:
            raw_text = getattr(node, "text", "") or ""
            for chunk_text in _chunk_text(raw_text):
                chunks.append({
                    "id": uuid.uuid4().hex[:10],
                    "document_id": document_id,
                    "filename": filename,
                    "type": file_type,
                    "text": chunk_text,
                    "page": page_number,
                    "section": None,
                    "relevanceScore": 0.0,
                })
        chunk_time = time.time() - chunk_start
        logger.info(f"  ✓ Text chunked ({len(chunks)} chunks) in {chunk_time:.2f}s")

        # Generate embeddings for chunks
        if chunks:
            embed_start = time.time()
            chunk_texts = [c["text"] for c in chunks]
            embeddings = generate_embeddings(chunk_texts)
            
            # Attach embeddings so every chunk stored in MongoDB is fully indexed.
            for chunk, embedding in zip(chunks, embeddings):
                chunk["embedding"] = embedding.tolist()  # Store as list in MongoDB
            embed_time = time.time() - embed_start
            logger.info(f"  ✓ Embeddings generated in {embed_time:.2f}s")

        # Create summary
        summary_source = " ".join(chunk["text"] for chunk in chunks) or ""
        summary = _make_snippet(summary_source) if summary_source else "Uploaded successfully."

        # Create document record
        record = DocumentRecord(
            id=document_id,
            filename=filename,
            type=file_type,
            size=source_path.stat().st_size,
            pages=pages,
            chunks=len(chunks),
            status="ready",
            uploadedAt=uploaded_at,
            summary=summary,
        )

        # Save to MongoDB
        state_start = time.time()
        try:
            # Remove old version if exists
            self.db.documents.delete_one({"id": document_id})
            self.db.chunks.delete_many({"document_id": document_id})
            
            # Insert new document and chunks
            self.db.documents.insert_one(record.__dict__)
            if chunks:
                self.db.chunks.insert_many(chunks)

                # Keep FAISS aligned with the authoritative MongoDB chunk set.
                indexed_chunks = list(
                    self.db.chunks.find(
                        {"embedding": {"$exists": True}},
                        {"_id": 0, "id": 1, "embedding": 1},
                    )
                )
                rebuild_index_from_embeddings(indexed_chunks)
            
            state_time = time.time() - state_start
            logger.info(f"  ✓ State saved in {state_time:.2f}s")
        except Exception as e:
            logger.error(f"  ❌ Failed to save to MongoDB: {e}")
            raise

        total_time = time.time() - start_time
        logger.info(f"✅ Ingest completed in {total_time:.2f}s total")
        
        return record

    def search(self, query: str, limit: int = 4) -> List[Dict[str, Any]]:
        """Search chunks using hybrid approach: keyword search + vector similarity"""
        # Ensure embeddings are loaded before searching
        self._ensure_embeddings_loaded()
        
        tokens = re.findall(r"[a-z0-9]+", query.lower())
        
        # Get all chunks from MongoDB
        all_chunks = list(self.db.chunks.find({}, {"_id": 0}))
        
        # Method 1: Keyword-based scoring
        keyword_results: Dict[str, float] = {}
        for chunk in all_chunks:
            score = _score_chunk(tokens, chunk["text"])
            if score > 0:
                keyword_results[chunk["id"]] = score
        
        # Method 2: Vector-based (semantic) search
        vector_results: Dict[str, float] = {}
        try:
            vector_matches = search_vectors(query, top_k=limit * 2)
            for chunk_id, similarity in vector_matches:
                vector_results[chunk_id] = similarity
        except Exception as e:
            logger.warning(f"Vector search failed: {e}")
        
        # Combine results: prefer chunks that match both keyword and vector search
        combined_scores: Dict[str, float] = {}
        for chunk in all_chunks:
            chunk_id = chunk["id"]
            keyword_score = keyword_results.get(chunk_id, 0.0)
            vector_score = vector_results.get(chunk_id, 0.0)
            
            # Weighted combination (70% keyword, 30% vector for balance)
            combined = (keyword_score * 0.7) + (vector_score * 0.3)
            if combined > 0:
                combined_scores[chunk_id] = combined
                chunk["relevanceScore"] = combined
        
        # Sort and return top results
        results = [c for c in all_chunks if c["id"] in combined_scores]
        results.sort(key=lambda x: combined_scores[x["id"]], reverse=True)
        return results[:limit]

    def answer(self, query: str, mode: str = "summary") -> Dict[str, Any]:
        """Generate answer from knowledge base"""
        matches = self.search(query)
        sources = [
            {
                "id": chunk["id"],
                "filename": chunk["filename"],
                "page": chunk.get("page"),
                "section": chunk.get("section"),
                "snippet": _make_snippet(chunk["text"]),
                "relevanceScore": chunk["relevanceScore"],
                "type": chunk["type"],
            }
            for chunk in matches
        ]

        agent_steps = [
            {
                "agent": "Planning Agent",
                "status": "done",
                "detail": "Detected a retrieval question and selected document search.",
                "duration": 86,
            },
            {
                "agent": "Retrieval Agent",
                "status": "done",
                "detail": f"Retrieved {len(sources)} relevant chunks from MongoDB.",
                "duration": 214,
            },
            {
                "agent": "Synthesis Agent",
                "status": "done",
                "detail": "Prepared a cited response from the retrieved passages.",
                "duration": 410,
            },
        ]

        if not sources:
            content = (
                "I could not find matching passages in the uploaded documents yet. "
                "Try uploading a PDF, HTML page, or text file, then ask the question again."
            )
            return {
                "content": content,
                "sources": [],
                "confidenceScore": 0.0,
                "coverageInfo": "No relevant documents indexed yet",
                "contradictions": [],
                "agentSteps": agent_steps,
                "answerMode": mode,
            }

        content = self._generate_answer(query, sources, mode)

        confidence = min(0.55 + (len(sources) * 0.12), 0.96)
        return {
            "content": content,
            "sources": sources,
            "confidenceScore": confidence,
            "coverageInfo": f"Found {len(sources)} relevant passages",
            "contradictions": [],
            "agentSteps": agent_steps,
            "answerMode": mode,
        }

    def _generate_answer(self, query: str, sources: List[Dict[str, Any]], mode: str) -> str:
        prompt = _build_answer_prompt(query, sources, mode)
        try:
            response = generate_text(prompt, max_new_tokens=300, temperature=0.3)
            if response:
                return response
        except Exception as exc:
            logger.warning("Falling back to MongoDB snippet synthesis because Hugging Face generation failed: %s", exc)

        content = f"Based on the {len(sources)} relevant documents found, here's what I found:\n\n"
        content += "\n".join([f"- {source['snippet'][:100]}..." for source in sources])
        return content


# Create global store instance
STORE = MongoKnowledgeStore()
