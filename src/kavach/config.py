"""Application configuration, loaded from environment / ``.env``.

App settings use the ``KAVACH_`` prefix. Provider API keys (GOOGLE_API_KEY,
GROQ_API_KEY, LANGSMITH_*) are intentionally *not* modelled here — the provider
libraries read those canonical names from the environment directly; we just make
sure ``.env`` is loaded (see ``kavach.llm``).
"""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="KAVACH_",
        extra="ignore",
        case_sensitive=False,
    )

    # --- LLM ---
    llm_provider: str = "google_genai"  # google_genai | groq | ollama
    llm_model: str = "gemini-3.8-flash"  # current as of 2026-12
    llm_temperature: float = 0.0
    llm_fallback_providers: list[str] = Field(default_factory=lambda: ["groq", "ollama"])
    llm_max_retries: int = 2
    ollama_base_url: str = "http://localhost:11434"

    # LLM assists are OPT-IN. The deterministic rules + tools are the workhorse and
    # run instantly at ₹0; the LLM adds (a) fuzzy entity extraction (company/title)
    # and (b) tool ordering/early-stop. Both are OFF by default because Gemini 3.x
    # "thinking" makes structured calls slow (~30s) — too slow for a chat bot. Turn
    # them on for richer analysis when latency isn't critical. Forced off in tests.
    use_llm_planner: bool = False
    use_llm_extract: bool = False
    # OCR: Tesseract is used for images when available; this opt-in fallback sends
    # the image to a vision LLM (Gemini) when Tesseract is missing or yields nothing.
    use_vision_fallback: bool = False

    # Network-dependent tool behavior. Off in tests for offline determinism.
    # When off, domain_check does look-alike analysis only (no WHOIS/DNS) and
    # company_verifier is skipped. link_analyzer is pure-rules regardless; it only
    # follows redirects when link_follow_redirects is on (off by default — SSRF risk).
    enable_network_tools: bool = True
    link_follow_redirects: bool = False
    enable_rag: bool = True  # scam-pattern retrieval; off in tests (avoids model download)

    # --- guardrails / budgets ---
    max_steps: int = 6
    token_budget: int = 20_000
    tool_timeout_s: float = 10.0

    # --- persistence ---
    database_url: str = "postgresql+psycopg://kavach:kavach@localhost:5432/kavach"
    retention_days: int = 7

    # --- API gateway (M3) ---
    api_key: str | None = None  # if set, /investigate & /cases require this X-API-Key
    rate_limit: str = "60/minute"  # in-process per-client limit (slowapi)

    # --- Telegram bot (M3) ---
    telegram_bot_token: str | None = None
    telegram_webhook_secret: str | None = None  # verifies Telegram webhook calls
    public_base_url: str | None = None  # e.g. https://<tunnel> for webhook registration

    # --- privacy ---
    redact_pii_in_logs: bool = True

    # --- rag (used from M2) ---
    chroma_path: str = ".chroma"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache
def get_settings() -> Settings:
    """Cached settings singleton. Call this, don't instantiate Settings directly."""
    return Settings()
