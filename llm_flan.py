import os
import re
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from services.network import configure_network

load_dotenv(Path(__file__).resolve().parent / ".env")
configure_network()

MODEL_NAME = "Qwen/Qwen2.5-7B-Instruct:together"
VALID_LABELS = {"question", "summary", "comparison", "definition", "other"}

client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=os.getenv("HF_TOKEN") or os.getenv("HUGGINGFACE_API_KEY"),
)


def _parse_label(raw_output: str) -> str:
    cleaned = raw_output.strip().lower()
    if cleaned in VALID_LABELS:
        return cleaned

    match = re.search(r"\b(question|summary|comparison|definition|other)\b", cleaned)
    if match:
        return match.group(1)

    raise RuntimeError(f"Unexpected classification output: {raw_output!r}")


def classify_intent(query: str) -> str:
    if not query.strip():
        raise ValueError("query cannot be empty")

    prompt = (
        "You are an intent classifier.\n"
        "Classify the query into one of:\n"
        "[question, summary, comparison, definition, other]\n\n"
        "Only return the label.\n\n"
        f"Query: {query}"
    )

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        max_tokens=8,
        temperature=0.0,
    )
    content = response.choices[0].message.content or ""
    return _parse_label(content)
