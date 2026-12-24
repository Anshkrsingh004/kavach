"""LLM access layer: one place that knows how to build chat models.

Design goals (₹0, free-tier-resilient):
  * **Model-agnostic** — everything goes through ``init_chat_model`` so the
    provider is config, not code.
  * **Resilient** — each model gets retry (exponential backoff + jitter) and the
    primary falls back to the next provider on failure (e.g. a 429 storm).
  * **Cheap** — a process-wide response cache makes repeated identical prompts
    (eval sweeps, retries, tests) free.

Nothing here contacts a provider at import time; models are built lazily on first
use, so the test suite (fake models) never needs a provider package or API key.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from functools import lru_cache
from typing import Any

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.caches import InMemoryCache
from langchain_core.globals import set_llm_cache
from langchain_core.language_models import BaseChatModel
from langchain_core.runnables import Runnable

from kavach.config import get_settings

load_dotenv()  # make GOOGLE_API_KEY / GROQ_API_KEY / LANGSMITH_* visible to provider libs
logger = logging.getLogger(__name__)

# Process-wide response cache. In-memory for now; swap to a persistent SQLite
# cache (via langchain-community) in M4 to speed up eval sweeps across runs.
set_llm_cache(InMemoryCache())

# Each provider names its models differently, so fallbacks can't reuse the
# primary's model string.
# Current as of 2026-12. Provider model ids churn — if a call 404s with
# "model not found", re-check with `uv run python scripts/check_llm.py` and update here.
PROVIDER_DEFAULT_MODEL: dict[str, str] = {
    "google_genai": "gemini-3.8-flash",
    "groq": "openai/gpt-oss-20b",
    "ollama": "llama3.2",
}


def _build(provider: str, model: str) -> BaseChatModel:
    s = get_settings()
    kwargs: dict[str, Any] = {"temperature": s.llm_temperature}
    if provider == "ollama":
        kwargs["base_url"] = s.ollama_base_url
    return init_chat_model(model, model_provider=provider, **kwargs)


def _compose(make_one: Callable[[str, str], Runnable]) -> Runnable:
    """Build the primary model + provider fallback chain from a per-model factory.

    Primary provider/model come from :class:`~kavach.config.Settings`; fallbacks
    use :data:`PROVIDER_DEFAULT_MODEL`. A fallback whose package is missing/
    misconfigured is skipped with a warning; a missing *primary* provider raises on
    first use with the provider library's own (clear) error.
    """
    s = get_settings()
    primary = make_one(s.llm_provider, s.llm_model)
    fallbacks: list[Runnable] = []
    for p in s.llm_fallback_providers:
        if p == s.llm_provider:
            continue
        model = PROVIDER_DEFAULT_MODEL.get(p)
        if not model:
            continue
        try:
            fallbacks.append(make_one(p, model))
        except Exception as exc:  # provider pkg missing / misconfigured
            logger.warning("fallback provider %r unavailable, skipping: %s", p, exc)
    return primary.with_fallbacks(fallbacks) if fallbacks else primary


def _retrying(provider: str, model: str) -> Runnable:
    return _build(provider, model).with_retry(stop_after_attempt=get_settings().llm_max_retries)


@lru_cache
def get_chat_model() -> Runnable:
    """The configured chat model with retry + provider fallback chain (text in/out)."""
    return _compose(_retrying)


@lru_cache
def get_structured_model(schema: type) -> Runnable:
    """Chat model constrained to emit an instance of ``schema`` (a Pydantic model).

    ``with_structured_output`` is applied to each *base* model BEFORE composing
    retry/fallbacks — it doesn't exist on an already-wrapped runnable.
    """
    retries = get_settings().llm_max_retries

    def make(provider: str, model: str) -> Runnable:
        return (
            _build(provider, model)
            .with_structured_output(schema)
            .with_retry(stop_after_attempt=retries)
        )

    return _compose(make)


def approx_tokens(text: str) -> int:
    """Cheap, provider-agnostic token estimate (~4 chars/token).

    Good enough to enforce a per-investigation budget without pulling a tokenizer
    dependency. Replace with a real tokenizer if precise accounting is needed.
    """
    return max(1, len(text) // 4)
