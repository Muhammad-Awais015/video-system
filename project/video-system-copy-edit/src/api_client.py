"""One client for three providers. Pick one in .env with PROVIDER=.

- openrouter (default now — you already have this key in your Gen project)
  Base: https://openrouter.ai/api/v1, key: OPENROUTER_API_KEY
  Model: OPENROUTER_MODEL, default openrouter/free
  openrouter/free is OpenRouter's free router — it picks a free model
  for you, so it does not break when one :free model is removed.
  (2026-12-08: meta-llama/llama-3.3-70b-instruct:free stopped being
  free — OpenRouter returned 404 "use meta-llama/llama-3.3-70b-instruct"
  paid instead. That is why the default is now openrouter/free, and
  the code below also falls back to it automatically on a 404.)
  Paid models work too — same key, just change the name in .env.
  OpenRouter is OpenAI-compatible, so the code is the same as Meta's.
  It has NO built-in web search, so research uses the free web
  search in research.py (DuckDuckGo / Wikipedia).

- meta (paid, optional)
  Base: https://api.meta.ai/v1, key: MODEL_API_KEY
  Models: muse-wonder-1.0 (best script), muse-spark-1.3 (cheaper)
  Chat Completions: text only, NO web search. Use for Step 1 Script.
  Responses API: has a built-in web_search tool. Use for Step 0 Research.

- ollama (free local, no key)
  Set PROVIDER=ollama. Runs qwen2.5:7b-instruct on your own computer.
  See FREE_SETUP.md. FREE_MODE=1 is the old name for this — it still works.
"""
import os
from dotenv import load_dotenv

load_dotenv()

PROVIDER = os.getenv("PROVIDER", "openrouter" if os.getenv("OPENROUTER_API_KEY") else "ollama").lower()
if os.getenv("FREE_MODE", "0") == "1":
    PROVIDER = "ollama"

META_BASE_URL = os.getenv("META_BASE_URL", "https://api.meta.ai/v1")
META_MODEL = os.getenv("META_MODEL", "muse-wonder-1.0")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openrouter/free")
# Fallbacks if the model in .env is removed from the free tier (404).
OPENROUTER_FALLBACKS = ["openrouter/free", "google/gemma-4-26b-a4b-it:free", "nvidia/nemotron-3.5-lightning:free"]

def provider() -> str:
    return PROVIDER

def is_free() -> bool:
    # Free = local Ollama, or an OpenRouter :free model / free router (costs $0)
    return PROVIDER == "ollama" or OPENROUTER_MODEL.endswith(":free") or OPENROUTER_MODEL == "openrouter/free"

def get_client():
    """Paid Meta mode only — returns the OpenAI client for Meta."""
    from openai import OpenAI
    key = os.getenv("MODEL_API_KEY")
    if not key:
        raise RuntimeError("MODEL_API_KEY is missing. Set PROVIDER=openrouter with OPENROUTER_API_KEY, or PROVIDER=ollama for free local.")
    return OpenAI(base_url=META_BASE_URL, api_key=key)

def get_model() -> str:
    if PROVIDER == "openrouter":
        return OPENROUTER_MODEL
    if PROVIDER == "ollama":
        return os.getenv("OLLAMA_MODEL", "qwen2.5:7b-instruct")
    return META_MODEL

def _openai_chat(base_url: str, api_key: str, model: str, system_prompt: str, user_prompt: str, temperature: float) -> str:
    from openai import OpenAI
    client = OpenAI(base_url=base_url, api_key=api_key)
    # Try the requested model first, then fall back to free models.
    # OpenRouter removes :free models without warning (404), so a
    # single fixed model name will break — this is the fix for that.
    candidates = [model]
    if base_url == OPENROUTER_BASE_URL:
        candidates += [m for m in OPENROUTER_FALLBACKS if m != model]
    last_error = None
    for m in candidates:
        try:
            resp = client.chat.completions.create(
                model=m,
                temperature=temperature,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            if m != model:
                print(f"Model {model} was unavailable, used {m} instead.")
            return resp.choices[0].message.content
        except Exception as e:
            last_error = e
            # Only retry on "model not found / unavailable" (404).
            # A wrong key (401) or other error should fail fast.
            if "404" not in str(e) and "NotFound" not in type(e).__name__:
                raise
            print(f"Model {m} unavailable ({e}), trying next free model...")
    raise last_error

def chat(system_prompt: str, user_prompt: str, temperature: float = 0.7) -> str:
    """One chat call, any provider. Returns the model's text."""
    if PROVIDER == "ollama":
        from local_client import chat as local_chat, check
        check()
        return local_chat(system_prompt, user_prompt, temperature)
    if PROVIDER == "openrouter":
        key = os.getenv("OPENROUTER_API_KEY")
        if not key:
            raise RuntimeError("OPENROUTER_API_KEY is missing. Put your OpenRouter key in .env — the same key from your Gen project's .env file.")
        return _openai_chat(OPENROUTER_BASE_URL, key, OPENROUTER_MODEL, system_prompt, user_prompt, temperature)
    # meta
    return _openai_chat(META_BASE_URL, os.getenv("MODEL_API_KEY", ""), META_MODEL, system_prompt, user_prompt, temperature)
