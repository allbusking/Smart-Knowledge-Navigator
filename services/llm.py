import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from services.network import configure_network

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
configure_network()

MODEL_NAME = "Qwen/Qwen2.5-7B-Instruct:together"
API_KEY = os.getenv("HF_TOKEN", "").strip() or os.getenv("HUGGINGFACE_API_KEY", "").strip()

client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=API_KEY or None,
)


def is_configured() -> bool:
    return bool(API_KEY)


def generate_text(
    prompt: str,
    *,
    max_new_tokens: int = 200,
    temperature: float = 0.3,
) -> str:
    if not prompt.strip():
        raise ValueError("prompt cannot be empty")
    if not is_configured():
        raise RuntimeError("HF_TOKEN or HUGGINGFACE_API_KEY is not configured")

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        max_tokens=max_new_tokens,
        temperature=temperature,
    )
    return (response.choices[0].message.content or "").strip()


def test_llm() -> str:
    return generate_text(
        "Explain photosynthesis in simple terms.",
        max_new_tokens=100,
    )
