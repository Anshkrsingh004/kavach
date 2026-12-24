"""Verify your LLM provider keys + model ids work (one tiny call each).

    uv run python scripts/check_llm.py

Reads keys from .env. Needs the `llm` extra:  uv sync --group dev --extra llm
This is the fastest way to catch a bad key, a wrong model id, or a rate-limit
before you build the agent on top of it.
"""

from __future__ import annotations

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

from kavach.llm import PROVIDER_DEFAULT_MODEL

load_dotenv()


def check(provider: str, model: str) -> bool:
    try:
        llm = init_chat_model(model, model_provider=provider, temperature=0)
        reply = llm.invoke("Reply with the single word: pong")
        text = getattr(reply, "content", reply)
        print(f"[OK]   {provider}:{model} -> {text!r}")
        return True
    except Exception as exc:
        print(f"[FAIL] {provider}:{model} -> {type(exc).__name__}: {exc}")
        return False


def main() -> None:
    providers = ["google_genai", "groq"]  # ollama is local-only; not checked here
    results = [check(p, PROVIDER_DEFAULT_MODEL[p]) for p in providers]
    print(f"\n{sum(results)}/{len(results)} providers reachable.")


if __name__ == "__main__":
    main()
