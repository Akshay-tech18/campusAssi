import json
import requests

from src.config import OLLAMA_BASE_URL, OLLAMA_MODEL


def _build_prompt(query: str, context: list[str]) -> str:
    ctx = "\n\n".join(context) if context else "No relevant context found."
    return (
        "You are a helpful campus assistant. Answer using the provided context.\n"
        "If the context doesn't contain the answer, say so politely.\n"
        "Keep answers concise.\n\n"
        f"Context:\n{ctx}\n\n"
        f"Question: {query}\n"
        "Answer:"
    )


def ask(query: str, context: list[str]) -> str:
    prompt = _build_prompt(query, context)

    resp = requests.post(
        f"{OLLAMA_BASE_URL}/api/generate",
        json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
        timeout=120,
    )
    resp.raise_for_status()
    return resp.json()["response"].strip()
