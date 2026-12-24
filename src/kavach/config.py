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
    llm_max_retries: int = 4
    ollama_base_url: str = "http://localhost:11434"

    # --- guardrails / budgets ---
    max_steps: int = 6
    token_budget: int = 20_000
    tool_timeout_s: float = 10.0

    # --- persistence (used from M2) ---
    database_url: str = "postgresql+psycopg://kavach:kavach@localhost:5432/kavach"
    retention_days: int = 7

    # --- privacy ---
    redact_pii_in_logs: bool = True

    # --- rag (used from M2) ---
    chroma_path: str = ".chroma"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache
def get_settings() -> Settings:
    """Cached settings singleton. Call this, don't instantiate Settings directly."""
    return Settings()
