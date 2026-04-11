from __future__ import annotations

from dataclasses import asdict, dataclass
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import uuid
import time
import logging
from typing import Any, Dict, Iterable, List, Optional

if __package__ is None or __package__ == "":
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from services.llm import generate_text
else:
    from services.llm import generate_text

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATA_DIR = Path(__file__).resolve().parent / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
STATE_FILE = DATA_DIR / "knowledge_state.json"

DATA_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_CHUNK_SIZE = 800
DEFAULT_CHUNK_OVERLAP = 120
MAX_SNIPPET_CHARS = 260
MAX_PROMPT_SNIPPET_CHARS = 700

def _build_answer_prompt(query: str, sources: List[Dict[str, Any]], mode: str) -> str:
    mode_instruction = {
        "summary": "Give a concise answer in 1-2 short paragraphs.",
        "detailed": "Give a detailed but grounded answer with clear structure.",
        "bullets": "Answer using short bullet points.",
    }.get(mode, "Give a concise grounded answer.")

    context_blocks = []
    for index, source in enumerate(sources, start=1):
        location = source["filename"]
        if source.get("page"):
            location = f"{location} page {source['page']}"
        if source.get("section"):
            location = f"{location}, section {source['section']}"
        snippet = source["snippet"][:MAX_PROMPT_SNIPPET_CHARS]
        context_blocks.append(f"[Source {index}] {location}\n{snippet}")

    context = "\n\n".join(context_blocks)
    return (
        "You are answering a user question using only the retrieved document evidence.\n"
        f"{mode_instruction}\n"
        "If the evidence is incomplete, say so briefly.\n"
        "Do not invent facts beyond the context.\n\n"
        f"Question: {query}\n\n"
        f"Context:\n{context}\n\n"
        "Answer:"
    )


@dataclass
class ChunkRecord:
    id: str
    document_id: str
    filename: str
    type: str
    text: str
    page: Optional[int]
    section: Optional[str]
    relevanceScore: float


@dataclass
class DocumentRecord:
    id: str
    filename: str
    type: str
    size: int
    pages: Optional[int]
    chunks: int
    status: str
    uploadedAt: str
    summary: str


@dataclass
class ParsedDocument:
    text: str


class _HTMLTextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._chunks: List[str] = []
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs: List[tuple[str, Optional[str]]]) -> None:
        if tag.lower() in {"script", "style", "noscript"}:
            self._skip_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in {"script", "style", "noscript"} and self._skip_depth > 0:
            self._skip_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._skip_depth == 0:
            text = data.strip()
            if text:
                self._chunks.append(text)

    def text(self) -> str:
        return re.sub(r"\s+", " ", " ".join(self._chunks)).strip()


def _slugify_filename(filename: str) -> str:
    base = re.sub(r"[^a-zA-Z0-9._-]+", "_", filename).strip("._-")
    return base or "document"


def _read_json_state() -> Dict[str, Any]:
    if not STATE_FILE.exists():
        return {"documents": [], "chunks": []}
    with STATE_FILE.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _write_json_state(state: Dict[str, Any]) -> None:
    with STATE_FILE.open("w", encoding="utf-8") as handle:
        json.dump(state, handle, ensure_ascii=False, indent=2)


def _normalize_type(filename: str, provided_type: Optional[str] = None) -> str:
    # First, try to get type from MIME type if provided
    if provided_type:
        normalized = provided_type.lower()
        mime_map = {
            "application/pdf": "pdf",
            "text/html": "html",
            "text/plain": "txt",
            "application/xhtml+xml": "html",
            "text/x-python": "txt",
            "application/json": "txt",
        }
        if normalized in mime_map:
            return mime_map[normalized]
        # If MIME type ends with specific type, use that
        if normalized.endswith("/html"):
            return "html"
        if normalized.endswith("/plain"):
            return "txt"
    
    # Fall back to file extension
    suffix = Path(filename).suffix.lower().lstrip(".")
    if suffix in {"jpeg", "jpg", "png"}:
        return "image"
    if suffix in {"pdf", "txt", "html", "htm"}:
        return suffix if suffix != "htm" else "html"
    
    # Default to txt for unknown types
    return "txt"


def _load_text_file(path: Path) -> str:
    for encoding in ("utf-8", "utf-8-sig", "cp1252", "latin-1"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    return path.read_text(encoding="utf-8", errors="ignore")


def _extract_html_text(path: Path) -> str:
    parser = _HTMLTextExtractor()
    parser.feed(_load_text_file(path))
    return parser.text()


def _extract_pdf_pages(path: Path) -> List[str]:
    try:
        from pypdf import PdfReader
    except ImportError as exc:  # pragma: no cover - exercised when dependency is missing
        raise RuntimeError(
            "PDF support requires the optional 'pypdf' package. Install backend requirements to enable PDF ingestion."
        ) from exc

    reader = PdfReader(str(path))
    pages: List[str] = []
    for page in reader.pages:
        page_text = (page.extract_text() or "").strip()
        pages.append(re.sub(r"\s+", " ", page_text))
    return pages


def _chunk_text(text: str) -> List[str]:
    normalized = re.sub(r"\s+", " ", text).strip()
    if not normalized:
        return []

    sentences = re.split(r"(?<=[.!?])\s+", normalized)
    chunks: List[str] = []
    current = ""

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue

        candidate = f"{current} {sentence}".strip() if current else sentence
        if len(candidate) <= DEFAULT_CHUNK_SIZE:
            current = candidate
            continue

        if current:
            chunks.append(current)

        if len(sentence) <= DEFAULT_CHUNK_SIZE:
            current = sentence
            continue

        start = 0
        step = max(DEFAULT_CHUNK_SIZE - DEFAULT_CHUNK_OVERLAP, 1)
        while start < len(sentence):
            piece = sentence[start : start + DEFAULT_CHUNK_SIZE].strip()
            if piece:
                chunks.append(piece)
            start += step
        current = ""

    if current:
        chunks.append(current)

    return chunks


def _score_chunk(query_tokens: Iterable[str], chunk_text: str) -> float:
    tokens = set(re.findall(r"[a-z0-9]+", chunk_text.lower()))
    query_set = set(query_tokens)
    if not tokens or not query_set:
        return 0.0
    overlap = len(tokens & query_set)
    density = overlap / max(len(query_set), 1)
    bonus = min(len(chunk_text) / 1200.0, 0.25)
    return round(min(density + bonus, 1.0), 4)


def _make_snippet(text: str) -> str:
    snippet = re.sub(r"\s+", " ", text).strip()
    if len(snippet) <= MAX_SNIPPET_CHARS:
        return snippet
    return snippet[: MAX_SNIPPET_CHARS - 1].rstrip() + "..."


class KnowledgeStore:
    def __init__(self) -> None:
        self._state = _read_json_state()

    def list_documents(self) -> List[DocumentRecord]:
        return [DocumentRecord(**doc) for doc in self._state.get("documents", [])]

    def ingest_file(self, source_path: Path, filename: str, content_type: Optional[str] = None) -> DocumentRecord:
        start_time = time.time()
        logger.info(f"🔄 Starting ingest of {filename}...")
        
        file_type = _normalize_type(filename, content_type)
        document_id = uuid.uuid4().hex[:10]
        uploaded_at = __import__("datetime").datetime.utcnow().isoformat() + "Z"
        stored_name = f"{document_id}_{_slugify_filename(filename)}"
        stored_path = UPLOAD_DIR / stored_name
        
        # Copy file
        copy_start = time.time()
        stored_path.write_bytes(source_path.read_bytes())
        copy_time = time.time() - copy_start
        logger.info(f"  ✓ File copied in {copy_time:.2f}s")

        documents: List[tuple[ParsedDocument, Optional[int]]] = []
        pages: Optional[int] = None
        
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
                # If PDF parsing fails, try as HTML or text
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
                # If HTML parsing fails, try as plain text
                logger.warning(f"  ⚠ HTML parsing failed. Trying as plain text...")
                documents = [(ParsedDocument(text=_load_text_file(stored_path)), None)]
            pages = None
        elif file_type in {"txt", "text"}:
            documents = [(ParsedDocument(text=_load_text_file(stored_path)), None)]
            pages = None
        else:
            # Try to parse as text by default
            try:
                documents = [(ParsedDocument(text=_load_text_file(stored_path)), None)]
                pages = None
            except Exception as e:
                raise ValueError(f"Could not parse file {filename}: {e}")

        chunks: List[ChunkRecord] = []
        chunk_start = time.time()
        for node, page_number in documents:
            raw_text = getattr(node, "text", "") or ""
            for chunk_text in _chunk_text(raw_text):
                chunks.append(
                    ChunkRecord(
                        id=uuid.uuid4().hex[:10],
                        document_id=document_id,
                        filename=filename,
                        type=file_type,
                        text=chunk_text,
                        page=page_number,
                        section=None,
                        relevanceScore=0.0,
                    )
                )
        chunk_time = time.time() - chunk_start
        logger.info(f"  ✓ Text chunked ({len(chunks)} chunks) in {chunk_time:.2f}s")

        summary_source = " ".join(chunk.text for chunk in chunks) or ""
        summary = _make_snippet(summary_source) if summary_source else "Uploaded successfully."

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

        # Save state
        state_start = time.time()
        self._state.setdefault("documents", [])
        self._state.setdefault("chunks", [])
        self._state["documents"] = [doc for doc in self._state["documents"] if doc["id"] != document_id]
        self._state["documents"].append(asdict(record))
        self._state["chunks"] = [chunk for chunk in self._state["chunks"] if chunk["document_id"] != document_id]
        self._state["chunks"].extend(asdict(chunk) for chunk in chunks)
        _write_json_state(self._state)
        state_time = time.time() - state_start
        logger.info(f"  ✓ State saved in {state_time:.2f}s")
        
        total_time = time.time() - start_time
        logger.info(f"✅ Ingest completed in {total_time:.2f}s total")
        return record

    def search(self, query: str, limit: int = 4) -> List[ChunkRecord]:
        tokens = re.findall(r"[a-z0-9]+", query.lower())
        results: List[ChunkRecord] = []
        for raw_chunk in self._state.get("chunks", []):
            chunk = ChunkRecord(**raw_chunk)
            chunk.relevanceScore = _score_chunk(tokens, chunk.text)
            if chunk.relevanceScore > 0:
                results.append(chunk)
        results.sort(key=lambda item: (item.relevanceScore, len(item.text)), reverse=True)
        return results[:limit]

    def answer(self, query: str, mode: str = "summary") -> Dict[str, Any]:
        matches = self.search(query)
        sources = [
            {
                "id": chunk.id,
                "filename": chunk.filename,
                "page": chunk.page,
                "section": chunk.section,
                "snippet": _make_snippet(chunk.text),
                "relevanceScore": chunk.relevanceScore,
                "type": chunk.type,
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
                "detail": f"Retrieved {len(sources)} relevant chunks from the local knowledge store.",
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
            "confidenceScore": round(confidence, 2),
            "coverageInfo": f"Answer based on {len(sources)} retrieved chunks",
            "contradictions": self._detect_contradictions(query, sources),
            "agentSteps": agent_steps,
            "answerMode": mode,
        }

    def _fallback_response(self, _query: str, sources: List[Dict[str, Any]], mode: str) -> str:
        lead = "Based on the uploaded documents, here is the most relevant evidence I found:"
        if mode == "bullets":
            bullet_lines = []
            for source in sources:
                location = source["filename"]
                if source.get("page"):
                    location = f"{location} p.{source['page']}"
                bullet_lines.append(f"- {location}: {source['snippet']}")
            return lead + "\n" + "\n".join(bullet_lines)

        body = [
            lead,
            "",
        ]
        for index, source in enumerate(sources, start=1):
            location = source["filename"]
            if source.get("page"):
                location = f"{location} p.{source['page']}"
            body.append(f"{index}. {location}: {source['snippet']}")
        body.append("")
        body.append("If you want, I can refine the answer with a different mode or compare specific documents.")
        return "\n".join(body)

    def _generate_answer(self, query: str, sources: List[Dict[str, Any]], mode: str) -> str:
        prompt = _build_answer_prompt(query, sources, mode)
        try:
            response = generate_text(prompt, max_new_tokens=300, temperature=0.3)
            if response:
                return response
        except Exception as exc:
            logger.warning("Falling back to local synthesis because Hugging Face generation failed: %s", exc)
        return self._fallback_response(query, sources, mode)

    def _detect_contradictions(self, query: str, sources: List[Dict[str, Any]]) -> List[str]:
        if len(sources) < 2:
            return []

        if not re.search(r"\b(compare|difference|contradiction|conflict|versus|vs)\b", query.lower()):
            return []

        snippets = [source["snippet"] for source in sources]
        conflict_hits = []
        for snippet in snippets:
            numbers = re.findall(r"\b\d+\b", snippet)
            if numbers:
                conflict_hits.append(numbers[0])
        if len(set(conflict_hits)) > 1:
            return [
                "Different retrieved passages mention different numeric details, so this answer may require manual verification."
            ]
        return []


STORE = KnowledgeStore()
