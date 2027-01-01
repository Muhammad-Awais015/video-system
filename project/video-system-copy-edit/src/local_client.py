"""Free local model client — Ollama, no key, no payment.
Runs on http://localhost:11434
Model: qwen2.5:7b-instruct (free, ~5 GB, `ollama pull qwen2.5:7b-instruct`)
Weak computer? Use qwen2.5:3b-instruct instead.

Same job as the paid API: take system prompt + user prompt,
return text. The pipeline code does not care which client it uses.
"""
import os, requests

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b-instruct")

def chat(system_prompt: str, user_prompt: str, temperature: float = 0.7) -> str:
    r = requests.post(
        f"{OLLAMA_URL}/api/chat",
        json={
            "model": OLLAMA_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "options": {"temperature": temperature},
            "stream": False,
        },
        timeout=600,
    )
    r.raise_for_status()
    return r.json()["message"]["content"]

def check() -> None:
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        r.raise_for_status()
    except Exception as e:
        raise RuntimeError(
            "Ollama is not running. Install it from https://ollama.com, "
            "then run: ollama pull qwen2.5:7b-instruct\n"
            f"Error: {e}"
        )
