# KNOWLEDGE OS - Product Requirements Document (PRD)

## Product Overview

**Product Name:** Knowledge OS  
**Category:** Local document retrieval and chat system

**Description:**  
Knowledge OS is a document-backed chat system that lets users upload PDF, HTML, and text files, then ask questions over the ingested content. The current implementation focuses on a working local demo: document upload, chunking with LlamaIndex, local retrieval, and cited answers in the UI.

## Problem Statement

Organizations waste time because knowledge is spread across many files and formats:

- Important documents are hard to search
- Answers are buried in PDFs, HTML pages, and text exports
- Teams need a fast way to inspect source passages
- Demo projects often overpromise and underdeliver on the ingestion pipeline

## Solution

Knowledge OS provides:

- A local ingestion backend
- PDF, HTML, and text support
- LlamaIndex-based chunking
- Source-backed answers in chat
- A clean upload and retrieval workflow

## Goals and Success Metrics

### Goals

- Make document ingestion reliable
- Keep the demo simple enough to run locally
- Return answers with visible source snippets
- Avoid external AI dependencies in the core flow

### Metrics

- Upload and indexing complete successfully for supported formats
- Retrieved answers include source references
- The app runs end-to-end with only local services

## Current Architecture

### Frontend

- Vite + React + TypeScript
- Tailwind CSS
- shadcn/ui
- Upload page and chat page connected to the backend

### Backend

- Small Python API server
- Local file storage for uploaded documents
- JSON-backed state for documents and chunks
- API routes for health, document listing, upload, and chat

### Document Processing

- PDF text extraction via `pypdf`
- HTML parsing via Python standard library tools
- Text file ingestion via direct file reads
- Chunking via LlamaIndex `SentenceSplitter`

## Ingestion Flow

1. User uploads a file
2. Backend stores the file locally
3. File content is extracted
4. LlamaIndex splits the content into chunks
5. Chunks are stored in local JSON state
6. Chat queries search the stored chunks
7. Matching chunks are returned as sources

### Supported Formats

- PDF
- HTML
- TXT

### Metadata Captured

- Source filename
- Page number when available
- Document type
- Timestamp
- Chunk count

## Chat System

### Layout

- Left sidebar for session navigation
- Main conversation area
- Source panel for snippets and metadata

### Response Behavior

- Answers are based on retrieved chunks
- Source snippets are shown in the UI
- Confidence and coverage labels are preserved in the interface
- Demo fallback data is used if the backend is unavailable

## Core Features

1. Document upload and management
2. Local document ingestion
3. Chunk-based retrieval
4. Source citations and snippets
5. Context-aware follow-up support

## Current Status

### Completed

- Frontend app scaffolding
- Landing page
- Chat UI
- Upload UI
- Local backend
- LlamaIndex chunking
- API integration between frontend and backend
- Gemini removal from the app flow

### In Progress / To Do

- Persistent storage beyond local JSON
- Vector search
- Higher quality citations and highlighting
- Automated tests for backend and upload flow
- Deployment setup

## Future Enhancements

- Vector database integration
- Hybrid retrieval
- Better ranking and reranking
- Confidence scoring
- Feedback loop
- Contradiction detection
- Multi-hop reasoning
- Workspace support

## Constraints

- Must stay hackathon-feasible
- Avoid overengineering
- Prefer a working local demo over complex infrastructure

## Final Positioning

Knowledge OS is not just a chatbot.

It is a local, explainable document retrieval system with a simple chat interface and a practical ingestion pipeline.

