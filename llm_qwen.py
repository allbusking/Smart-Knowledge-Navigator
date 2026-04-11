import os

from dotenv import load_dotenv
from huggingface_hub import InferenceClient

from services.network import configure_network

load_dotenv()
configure_network()

MODEL_NAME = "Qwen/Qwen2.5-0.5B-Instruct"
client = InferenceClient(
    provider="hf-inference",
    api_key=os.getenv("HUGGINGFACE_API_KEY"),
)


def generate_text(prompt: str) -> str:
    if not prompt.strip():
        raise ValueError("prompt cannot be empty")

    try:
        response = client.text_generation(
            prompt=prompt,
            model=MODEL_NAME,
            max_new_tokens=200,
            temperature=0.3,
        )
        return str(response).strip()
    except Exception as exc:
        print("FULL ERROR:", exc)
        raise RuntimeError(f"Failed: {str(exc)}") from exc
