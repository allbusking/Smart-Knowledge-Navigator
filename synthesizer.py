from __future__ import annotations

from typing import Any

from services.llm import generate_text


def _build_context(chunks: list[dict[str, Any]]) -> str:
    context_parts = []
    for index, chunk in enumerate(chunks, start=1):
        text = str(chunk.get("text", "")).strip()
        if not text:
            continue
        context_parts.append(f"[Chunk {index}]\n{text}")
    return "\n\n".join(context_parts)


def generate_answer(query, chunks, intent):
    if not str(query).strip():
        raise ValueError("query cannot be empty")

    top_chunks = list(chunks[:3]) if chunks else []
    context = _build_context(top_chunks)

    if not context:
        return {
            "answer": "Not found in documents",
            "sources": top_chunks,
        }

    prompt = (
        "You are a helpful assistant.\n"
        "Answer ONLY using the context.\n"
        "If not found, say 'Not found in documents'.\n\n"
        f"Context:\n{context}\n\n"
        f"Question:\n{query}"
    )

    answer = generate_text(prompt, max_new_tokens=300, temperature=0.1)
    return {
        "answer": answer or "Not found in documents",
        "sources": top_chunks,
    }
